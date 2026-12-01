"""Check Core Audio device selection without a physical Mac or audio driver."""
from server import select_macos_input


class CoreAudioDevices:
    def __init__(self, *devices):
        self.devices = tuple({'index': index, 'name': name, 'maxInputChannels': channels}
                             for index, (name, channels) in enumerate(devices))

    def get_device_count(self):
        return len(self.devices)

    def get_device_info_by_index(self, index):
        return self.devices[index]


devices = CoreAudioDevices(('Built-in Microphone', 1), ('BlackHole 16ch', 16),
                           ('BlackHole 2ch', 2), ('MacBook Speakers', 0))
assert select_macos_input(devices)['index'] == 2
assert select_macos_input(devices, 0)['name'] == 'Built-in Microphone'
try:
    select_macos_input(devices, 3)
except ValueError as error:
    assert 'no input channels' in str(error)
else:
    raise AssertionError('Accepted an output-only device as an input')

try:
    select_macos_input(CoreAudioDevices(('Built-in Microphone', 1), ('BlackHole 2ch', 0)))
except LookupError as error:
    assert 'BlackHole 2ch' in str(error)
else:
    raise AssertionError('Selected an unintended device without BlackHole')

print('PASS: Mac selects BlackHole stereo, honors an explicit input, and surfaces missing or invalid inputs')
