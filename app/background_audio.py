"""On-demand HLS for Safari's native audio player."""
import asyncio
import logging
import shutil
import subprocess
import time
from contextlib import suppress

from aiohttp import web

from paths import DATA_DIR, WEB_DIR


class BackgroundAudio:
    def __init__(self, port, make_track):
        self.folder = DATA_DIR / f'background-audio-{port}'
        self.playlist = self.folder / 'live.m3u8'
        self.make_track = make_track
        self.last_request = 0
        self.task = None
        self.started = asyncio.Event()

    async def encode(self, capture, executable):
        track = self.make_track(capture)
        chunk_size = capture.samples_per_chunk * capture.channels * 2
        process = None
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            for pattern in ('live.m3u8*', 'part-*.ts*'):
                for path in self.folder.glob(pattern):
                    path.unlink()
            process = await asyncio.create_subprocess_exec(
                executable, '-hide_banner', '-loglevel', 'error', '-f', 's16le',
                '-ar', str(capture.rate), '-ac', str(capture.channels), '-i', 'pipe:0',
                '-c:a', 'aac', '-b:a', '160k', '-f', 'hls', '-hls_time', '1',
                '-hls_list_size', '8', '-hls_delete_threshold', '4',
                '-hls_start_number_source', 'epoch',
                '-hls_flags', 'delete_segments+omit_endlist+temp_file',
                '-hls_segment_filename', 'part-%d.ts', self.playlist.name,
                cwd=self.folder, stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
            while time.monotonic() - self.last_request < 30:
                frame = await track.recv()
                process.stdin.write(bytes(frame.planes[0])[:chunk_size])
                await asyncio.wait_for(process.stdin.drain(), timeout=3)
                if not self.started.is_set() and len(list(self.folder.glob('part-*.ts'))) >= 3:
                    self.started.set()
        except Exception:
            logging.getLogger(__name__).exception('Background audio encoder stopped')
        finally:
            track.stop()
            if process is not None:
                with suppress(ProcessLookupError):
                    process.kill()
                await process.wait()
            self.started.set()

    async def playlist_response(self, request):
        self.last_request = time.monotonic()
        if self.task is None or self.task.done():
            executable = shutil.which('ffmpeg')
            if not executable:
                raise web.HTTPServiceUnavailable(text='FFmpeg is required for background audio.')
            self.started.clear()
            self.task = asyncio.create_task(self.encode(request.app['capture'], executable))
        try:
            await asyncio.wait_for(self.started.wait(), timeout=9)
        except TimeoutError:
            raise web.HTTPServiceUnavailable(text='Background audio did not start.') from None
        if self.task.done() or not self.playlist.is_file():
            raise web.HTTPServiceUnavailable(text='Background audio encoder is unavailable.')
        return web.Response(body=self.playlist.read_bytes(), content_type='application/vnd.apple.mpegurl',
                            headers={'Cache-Control': 'no-store'})

    async def segment_response(self, request):
        path = self.folder / request.match_info['segment']
        try:
            data = path.read_bytes()
        except FileNotFoundError:
            raise web.HTTPNotFound() from None
        self.last_request = time.monotonic()
        return web.Response(body=data, content_type='video/mp2t', headers={'Cache-Control': 'no-store'})

    async def close(self, _app):
        if self.task is not None:
            self.task.cancel()
            with suppress(asyncio.CancelledError):
                await self.task


def install_background_audio(app, port, make_track):
    stream = BackgroundAudio(port, make_track)

    async def player_page(_request):
        return web.FileResponse(WEB_DIR / 'background.html', headers={'Cache-Control': 'no-cache'})

    app.router.add_get('/background', player_page)
    app.router.add_get('/background/live.m3u8', stream.playlist_response)
    app.router.add_get(r'/background/{segment:part-\d+\.ts}', stream.segment_response)
    app.on_shutdown.insert(0, stream.close)
