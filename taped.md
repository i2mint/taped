> built 2026-12-24 05:32 UTC from c595ef1 (master) · taped 0.1.15. Details: build_info.json

# index.html.md

# taped

Python’s serene audio accessor

```bash
pip install taped
```

# A quick (audio) peep

## The simplest thing: `record`

```python
from taped import record

wf = record(3)  # record 3 seconds of audio, get a waveform (a list of samples) back
```

Call it with no `duration` and it records until you interrupt it (`Ctrl-C`), returning everything captured up to that point:

```python
wf = record()  # records until interrupted; you keep what was recorded
```

`duration` is in seconds by default, but `duration_unit` also takes `'minutes'` and `'samples'`. Give `egress` a filepath to also save what you recorded (you still get the waveform back), or a function to post-process it:

```python
wf = record(3, egress='my_recording.wav')  # saves the file, returns the waveform
n_samples = record(3, egress=len)          # returns len(wf) instead
```

The rest of the arguments choose the audio source and how it is read: `input_device_index` (index or name – see `list_recording_device_index_names` below), `sr`, `sample_width`, `chk_size` and `stream_buffer_size_s`. Which exceptions end a recording cleanly (instead of propagating) is itself an argument: `ignore_exceptions`, `(KeyboardInterrupt,)` by default.

`sample_width` decides the sample dtype, and not in the way you would guess: PyAudio opens the device as `int16` for 2 bytes, but as **`float32`** for 4 (there is no 32-bit-integer capture format), and 3 bytes comes back as `float64`. The supported widths are `taped.tools.SUPPORTED_SAMPLE_WIDTHS`.

## In a nutshell:

```python
from taped import LiveWf
live_wf = LiveWf()  # make a live audio waveform object (using defaults for every thing)
live_wf.start()  # start "recording"
wf_chunk = live_wf[:100]  # do stuff (here, grab the first 100 (numerical waveform) samples)
... # do other stuff (save audio, display, pipe into some ML pipeline...)
live_wf.stop()  # stop the live_wf acquisition
```

But obviously, there’s more to it. For a quick peep we’ll mention just two:

- **context manager**: `LiveWf`, like most stream providing objects, is best used as a context manager (it’s that `with...` thing), to automatically “clean up” when finished using.
- **input_device_index**: If you don’t specify any arguments when making a `LiveWf`, you’ll get defaults. You might want to check them out in case they’re not what you want. One crucial argument is the `input_device_index`, which specifies what the audio source actually is. You can get a list of choices by using the `list_recording_device_index_names` function:

```python
from taped import list_recording_device_index_names

list_recording_device_index_names()
```

```none
[(0, 'MacBook Pro Microphone'), (2, 'ZoomAudioDevice')]
```

```python
from taped import LiveWf

&#35; you can specify as an integer, a string, or a (int, string) tuple. 
&#35;Bare in mind that both integer index (and sometimes names) may change from one session to another.
input_device_index = 'MacBook Pro Microphone' 

&#35;note how we use a context manager here!
with LiveWf(input_device_index) as live_wf:  # could have also used integer index 0, or both index and name!
    # now live_wf acts (sort of) like a numpy array of live audio waveform
    # skip the first 10000, samples, then and get 110000 samples after that, taking every other sample (i.e. downsampling)
    chk = live_wf[10_000:110_000:2]  
    
len(chk), type(chk)
```

```none
(22050, list)
```

```python
from taped import disp_wf
disp_wf(chk, sr=live_wf.sr)  # will sound faster than normal because (remember) we down-sampled.
```

![image](https://user-images.githubusercontent.com/1906276/102552725-81a00a80-4076-11eb-9aba-2ecb8b71e36f.png)

Note, you can use `find_a_default_input_device_index` to find an input device index for you automatically. That’s what happens if you don’t specify any inputs to `LiveWf()`. But don’t trust that it will work every time. It’s behavior may change, but right now, it just looks for the first name with word `"microphone"` in the list of names, and if that’s not found, the first containing `"mic"`.

```python
from taped import find_a_default_input_device_index
input_device_index = find_a_default_input_device_index()
```

## So Basically…

Gives you access to your microphone as an iterator of numerical samples.

```pydocstring
>>> from itertools import islice
>>> from taped import LiveWf
>>>
>>> with LiveWf() as live_wf:
...     first_sample = next(live_wf)  # get a sample
...     second_sample = next(live_wf)  # get the next sample
...     ten_samples = list(islice(live_wf, 7))  # get the next 7 samples, using itertools.islice
...     a_3_6_slice = live_wf[3:6] # skip 3 samples and get 3 more (so up to 6), using [.] instead of islice
...     downsampled = live_wf[0:10:2]  # take every other sample (i.e. down-sampling) using [.]
>>> first_sample
-323
>>> second_sample
-1022
>>> ten_samples
[-1343, -1547, -1687, -1651, -1623, -1511, -1449]
>>> a_3_6_slice
[-1323, -1322, -1274]
>>> downsampled
[-1263, -1272, -1220, -1192, -1168]
```

From there, the sky is the limit.

For instance…

## Record and display audio from a microphone

```python
from taped import LiveWf, disp_wf
from itertools import islice

def record_and_display_audio_from_microphone(n_samples=10000, sample_rate=22050):
    with LiveWf(sr=sample_rate) as live_audio_stream:
        wf = list(islice(live_audio_stream, n_samples))
    return disp_wf(wf, sample_rate)

record_and_display_audio_from_microphone()
```

![image](https://user-images.githubusercontent.com/1906276/101562916-289cec00-397d-11eb-8a40-d3a7345e40da.png)

## Record and save audio from microphone

```python
from taped import LiveWf, disp_wf
import soundfile as sf  # pip install soundfile (or get your waveform_to_file function elsewhere)

def record_and_save_audio_from_microphone(filepath='tmp.wav', n_samples=10000, sample_rate=22050):
    with LiveWf(0, sr=sample_rate) as live_audio_stream:
        sf.write(filepath, 
                 data=list(islice(live_audio_stream, n_samples)), 
                 samplerate=sample_rate)

record_and_save_audio_from_microphone('myexample.wav')

# now read that file and display the sound
wf, sr = sf.read('myexample.wav')
disp_wf(wf, sr)
```

![image](https://user-images.githubusercontent.com/1906276/101563806-d1981680-397e-11eb-9f1e-fc35b9b1cc4a.png)

# A few more details

`taped` uses a layered approach.

The `LiveWf` class you know (and already love) is actually the forth of the following stack of layers:

- `BufferItems`: Provides the items from an audio sensor (also called a mic!); namely the bytes, but also other useful information: the start and end timestamps of the chunk, its frame count, and PortAudio’s status flags. See `taped.base.BufferItemOutput` for a field-by-field description.
- `ByteChunks`: Provides chunks of bytes from the mic. Essentially, extracts the bytes that the `BufferItems` items give you.
- `WfChunks`: Provides numerical waveform chunks; by default in the format of `numpy.array` `int16` integers.
- `LiveWf`: Gives you access to a fixed size buffer of the recent history of audio, in waveform format. Essentially, the `WfChunks` chained together in one continuous (but live/dynamic) array.

Defining a waveform “displayer”: if you want to display audio as a spectrogram, and actually play it (in a jupyter notebook), `pip install hum`.

```python
from contextlib import suppress

try:
    from hum import disp_wf
except ModuleNotFoundError:
    import matplotlib.pylab as plt
    disp_wf = plt.plot
```

Let’s get an `input_device_index` to use throughout our demo.

```python
from taped import find_a_default_input_device_index

input_device_index = find_a_default_input_device_index()
```

## BufferItems

`BufferItems` gives you a stream of 5-tuples containing sensor bytes, along with other information (timestamp etc.) that `stream2py`, which wraps `PyAudio` (itself a wrapper of `PortAudio`) gives us.

If you’re okay with the high level interfaces that `taped` offers, you may want to skip this `BufferItems` section. But if you want (or need) to peep under (the first level of) the hood, here’s what `BufferItems` is about.

```python
from taped.base import BufferItems

with BufferItems(input_device_index) as buffer_items:
    item = next(buffer_items)

print(f"item is a {type(item).__name__} (a namedtuple) with {len(item)} elements")
for i, x in enumerate(item):
    if isinstance(x, bytes):
        print(f"{i}: {item._fields[i]}: {len(x)} bytes: {x[:4]}...")
    else:
        print(f"{i}: {item._fields[i]}: {x}")
```

```none
item is a BufferItemOutput (a NamedTuple) with 5 elements
0: timestamp: 1608336556178995
1: bytes: 8192 bytes: b'\t\x00\x18\x00'...
2: frame_count: 4096
3: time_info: 1608336556271874
4: status_flags: 0
```

What each of those actually means is documented field by field in `taped.base.BufferItemOutput`’s docstring (`help(BufferItemOutput)`). Two of them are worth calling out here, because their names mislead:

- `timestamp` and `time_info` are the **start** and **end** of the chunk, both as numbers of **microseconds since the epoch**. So `time_info - timestamp` is the chunk’s duration in microseconds. They are `int` *or* `float` (`AudioSegment` declares `int | float`), and off a live mic they are usually floats — most chunk dates are interpolated from the frame rate rather than read off the host clock, so the duration is typically fractional too (e.g. `92879.75`). Don’t write `isinstance(item.timestamp, int)`, and don’t use one as an exact dict key. The whole numbers printed in the examples below are from a hand-made chunk.
- `time_info` is **not** a PortAudio `PaStreamCallbackTimeInfo` dict, despite the name. Older versions of the stack surfaced one here (with `current_time`, `input_buffer_adc_time` and `output_buffer_dac_time` keys); `audiostream2py` no longer does, so `time_info` is a plain number and subscripting it raises.

`status_flags` is a PortAudio status bitfield (`0` means no error); decode it with `audiostream2py.PaStatusFlags`.

```python
from time import sleep
from collections import namedtuple
from pprint import pprint

with BufferItems(input_device_index) as buffer_items:
    it = iter(buffer_items)  # note the iter(buffer_items) instead of just buffer_items!
    item = next(it)
    sleep(2)
    item2 = next(it)
    
data_names = ['timestamp', 'bytes', 'frame_count', 'time_info', 'status_flags']

def display_buffer_item(item):
    d = dict(zip(item._fields, item))
    d['bytes'] = f"{len(d['bytes'])} bytes: {d['bytes'][:4]}..."
    pprint(d)
        
print('\nitem') 
display_buffer_item(item)
print('\nitem2') 
display_buffer_item(item2)
```

```none
item
{'bytes': "8192 bytes: b'\\x05\\x00\\x0c\\x00'...",
 'frame_count': 4096,
 'status_flags': 0,
 'time_info': 1608236216621992,
 'timestamp': 1608236216529112}

item2
{'bytes': "8192 bytes: b'`\\xffR\\xff'...",
 'frame_count': 4096,
 'status_flags': 0,
 'time_info': 1608236216714871,
 'timestamp': 1608236216621991}
```

See that the two timestamps we get (the start of the chunk, and the end of it) each advance by about `4096 / 44100 = 0.09287...` seconds – the chunk size, in seconds – from one item to the next. Since both are in microseconds, that’s about `92879` of them.

```python
assert buffer_items.chk_size == 4096
assert buffer_items.sr == 44100
print("differences (in microseconds)...")
dict(
    timestamp=item2.timestamp - item.timestamp, 
    time_info=item2.time_info - item.time_info, 
    chunk_duration=item.time_info - item.timestamp,
)

```

```none
differences (in microseconds)...




{'timestamp': 92879,
 'time_info': 92879,
 'chunk_duration': 92880}
```

See that we have different bytes!

```python
assert item.bytes != item2.bytes
```

But add we used `it = buffer_items` directly instead of `it = iter(buffer_items)`, we would have gotten the same bytes.

Indeed, using `iter(...)` ensures that we “move forward” in our iteration, where as doing a `next(buffer_items)` would just give us the first chunk of the queue (that is, the oldest one). Until the buffer is full, that oldest chunk is always the same first one. Once the buffer is full, the `next(buffer_items)` will give us something different (at the rate of incoming chunks).

We can see this by making the buffer size (`stream_buffer_size_s`, whose default is 60 seconds) smaller. Study the following code to see what’s happening.

```python
import time

def take_a_nap(nap_time):
    print(f"After a {nap_time} seconds nap...")
    time.sleep(nap_time)
    
d = dict()
with BufferItems(stream_buffer_size_s=2) as s:
    d[0] = next(s)
    
    take_a_nap(1)
    d[1] = next(s)
    print(f"... chunk timestamp is {(d[1].timestamp - d[0].timestamp) / 1e6} later\n")
    
    take_a_nap(3)
    d[2] = next(s)
    print(f"... chunk timestamp is {(d[2].timestamp - d[1].timestamp) / 1e6} later\n")

    take_a_nap(1)
    d[3] = next(s)
    print(f"... chunk timestamp is {(d[3].timestamp - d[2].timestamp) / 1e6} later\n")
```

```none
Found MacBook Pro Microphone. Will use it as the default input device. It's index is 1
After a 1 seconds nap...
... chunk timestamp is 0.0 later

After a 3 seconds nap...
... chunk timestamp is 2.229115 later

After a 1 seconds nap...
... chunk timestamp is 1.021678 later
```

## ByteChunks

If you just want the bytes of the sensor, use this.

```python
from taped.base import ByteChunks


with ByteChunks(input_device_index) as byte_chks:
    byte_chk = next(byte_chks)

    
assert isinstance(byte_chk, bytes)  # now we're just getting bytes
len(byte_chk)
```

```none
8192
```

## WfChunks

If you want to consume your waveform chunks numpy arrays instead of bytes, use this.

```python
from taped.base import WfChunks


with WfChunks(input_device_index) as wf_chks:
    chk = next(wf_chks)

    
assert isinstance(chk, np.ndarray)  # it's a numpy array
assert isinstance(chk[0], np.int16) # ... of int16 integers
len(chk)
```

```none
4096
```

## LiveWf

And finally, if you’d like to imagine you had a single waveform, as an array (populated continuously with live data from your sensor), use this.

```python
from taped.base import LiveWf
from itertools import islice

with LiveWf(input_device_index) as live_wf:
    sample = next(live_wf)  # get one sample
    chk = list(islice(live_wf, 0, 20000))  # get 20K samples
    
assert isinstance(sample, np.int16)  # a sample is an int16
assert len(chk) == 20000  # chk is an array of 20K samples
```

```python
disp_wf(chk)
```

![image](https://user-images.githubusercontent.com/1906276/102552830-aeecb880-4076-11eb-8b3e-f02d2b4d42b5.png)

You can also access the `list(islice(..., start, stop, step))` samples through the `[...]` brackets interface.

```python
with LiveWf(input_device_index) as live_wf:
    chk = live_wf[10000:54100]  # skip the first 10000, and get 44100 samples after that
    
disp_wf(chk)
```

![image](https://user-images.githubusercontent.com/1906276/102552877-c461e280-4076-11eb-86fb-4e5ba338edcb.png)

```python
with LiveWf(input_device_index) as live_wf:
    chk = live_wf[0:44100:2]  # get samples 0 through 44100, but only every other sample (so, downsampling)
    
disp_wf(chk)  # if you listen to it with the sample sample rate, it will sound accelerated!
```

![image](https://user-images.githubusercontent.com/1906276/102552941-e6f3fb80-4076-11eb-81ab-d079a1f74a4b.png)


# api.html.md

# API reference

| [`taped`](_autosummary/taped.html.md#module-taped)   | Simple audio acquisition   |
|-----------------------------------------------------------------------|----------------------------|


# _autosummary/taped.html.md

# taped

Simple audio acquisition

### Modules

| [`base`](_autosummary/taped.base.html.md#module-taped.base)       | Base of taped objects                                              |
|-------------------------------------------------------------------------------|--------------------------------------------------------------------|
| [`display`](_autosummary/taped.display.html.md#module-taped.display) | Display utilities for audio waveforms.                             |
| [`tools`](_autosummary/taped.tools.html.md#module-taped.tools)     | Recording and playback tools for audio data.                       |
| [`util`](_autosummary/taped.util.html.md#module-taped.util)       | Utilities for audio processing and streaming in the taped package. |


# _autosummary/taped.base.html.md

# taped.base

Base of taped objects

This module provides classes and functions for handling audio streams and buffers.
It includes tools for capturing live audio from microphones, buffering audio data,
and converting between different audio representations.

The layers, from the mic outwards:

- `BaseBufferItems`: raw `audiostream2py.AudioSegment` objects off the device.
- `BufferItems`: those segments as [`BufferItemOutput`](_autosummary/taped.base.html.md#taped.base.BufferItemOutput) named tuples –
  read that class’s docstring for what each of the (PortAudio-inherited, and
  partly misleading) field names actually means today.
- `ByteChunks`: just the PCM bytes of each chunk.
- `WfChunks`: those bytes decoded into numerical waveform chunks.
- `LiveWf`: the `WfChunks` flattened into one continuous live sample stream.

### Examples

### Functions

| [`audio_segment_to_buffer_item_output`](_autosummary/taped.base.html.md#taped.base.audio_segment_to_buffer_item_output)(segment)   | Convert an `audiostream2py.AudioSegment` to a [`BufferItemOutput`](_autosummary/taped.base.html.md#taped.base.BufferItemOutput).   |
|-------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| [`positive_slice_version`](_autosummary/taped.base.html.md#taped.base.positive_slice_version)(slice_, sliced_obj_len) | Returns a slice where negative start and stops are replaced with their positive correspondence.                    |

### Classes

| [`BaseBufferItems`](_autosummary/taped.base.html.md#taped.base.BaseBufferItems)([input_device_index, sr, ...])   | A generator of live chunks of audio bytes taken from a stream sourced from specified microphone.   |
|---------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| [`BufferItemOutput`](_autosummary/taped.base.html.md#taped.base.BufferItemOutput)(timestamp, bytes, ...)          | One item of a `BufferItems` stream: a chunk of mic bytes plus its metadata.                        |
| [`BufferItems`](_autosummary/taped.base.html.md#taped.base.BufferItems)([input_device_index, sr, ...])       |                                                                                                    |
| [`ByteChunks`](_autosummary/taped.base.html.md#taped.base.ByteChunks)([input_device_index, sr, ...])        |                                                                                                    |
| [`LiveWf`](_autosummary/taped.base.html.md#taped.base.LiveWf)([input_device_index, sr, ...])            |                                                                                                    |
| [`WfChunks`](_autosummary/taped.base.html.md#taped.base.WfChunks)([input_device_index, sr, ...])          | Decode the byte chunks of `ByteChunks` into numerical waveform chunks.                             |

### *class* taped.base.BaseBufferItems(input_device_index=None, sr=44100, sample_width=2, chk_size=4096, stream_buffer_size_s=60, verbose=False)

Bases: `Creek`

A generator of live chunks of audio bytes taken from a stream sourced from specified microphone.

* **Parameters:**
  * **input_device_index** ([`int`](https://docs.python.org/3/builtins/functions.html#int) | [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Index of Input Device to use. Unspecified (or None) uses default device.
  * **sr** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Specifies the desired sample rate (in Hz)
  * **sample_bytes** – Sample width in bytes (1, 2, 3, or 4)
  * **sample_width** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Specifies the number of frames per buffer.
  * **stream_buffer_size_s** ([`float`](https://docs.python.org/3/builtins/functions.html#float) | [`int`](https://docs.python.org/3/builtins/functions.html#int)) – How many seconds of data to keep in the buffer (i.e. how far in the past you can see)

### *class* taped.base.BufferItemOutput(timestamp, bytes, frame_count, time_info, status_flags)

Bases: [`NamedTuple`](https://docs.python.org/3/library/typing.html#typing.NamedTuple)

One item of a `BufferItems` stream: a chunk of mic bytes plus its metadata.

The field names come from PortAudio (through PyAudio, then `audiostream2py`),
but two of them no longer mean what the PortAudio names suggest – see
`time_info` below. What follows is the *current* meaning of each field, as
produced by [`audio_segment_to_buffer_item_output()`](_autosummary/taped.base.html.md#taped.base.audio_segment_to_buffer_item_output) from an
`audiostream2py.AudioSegment`.

## Fields

timestamp:
: The `AudioSegment.start_date`: when the *first* frame of this chunk was
  captured, as a number of **microseconds** since the epoch (not seconds,
  and not a PortAudio clock reading). This is the field to use to place a
  chunk on a wall-clock timeline. It is an `int` *or* a `float`:
  `AudioSegment` declares `start_date: int | float`, and live capture
  normally yields floats, because most chunk dates are interpolated from
  the frame rate rather than read off the host clock. Do not test it with
  `isinstance(..., int)`, and do not assume integral microsecond
  arithmetic.

bytes:
: The `AudioSegment.waveform`: the raw PCM bytes of the chunk, exactly as
  the device produced them. Interpreting them as numbers needs the sample
  width and channel count the stream was opened with – which is what
  `ByteChunks`/`WfChunks` do for you (see `taped.util.bytes_to_waveform`).

frame_count:
: Number of frames (samples per channel) in this chunk. With the default
  `chk_size` of 4096 and a sample width of 2, `len(bytes) == 8192`, i.e.
  `len(bytes) == frame_count * sample_width * n_channels`.

time_info:
: **Not a PortAudio time-info dict.** This is the `AudioSegment.end_date`:
  a single number, in the same microsecond-epoch unit (and of the same
  `int | float` type) as `timestamp`, marking the end of the chunk. So
  `time_info - timestamp` is the chunk’s duration in microseconds –
  itself often fractional – and it is *not* subscriptable. PortAudio’s
  `PaStreamCallbackTimeInfo` dict (`current_time`,
  `input_buffer_adc_time`, `output_buffer_dac_time`) used to land here
  in older versions; `audiostream2py` no longer surfaces it. See the
  “Historical” note below for what those keys meant.

status_flags:
: A PortAudio status bitfield reporting stream health for this chunk.
  `0` means no error. Decode it with `audiostream2py.PaStatusFlags`,
  an `IntFlag` whose members are `paNoError`, `paInputUnderflow`,
  `paInputOverflow`, `paOutputUnderflow`, `paOutputOverflow`,
  `paPrimingOutput` and `hostTimeSync`. For a worked example of acting
  on it (starting a new file whenever a chunk reports an error), see
  `taped/examples/record_audio_to_files.py`.

## Historical: the PortAudio `PaStreamCallbackTimeInfo` fields

These are documented here because the `time_info` *name* comes from them,
and older `taped` output (and the README examples that recorded it) shows
them. They are **no longer available** through this class. All three are
`PaTime` values on PortAudio’s own stream clock – seconds, monotonic-ish,
with an arbitrary origin – and so are not comparable with `timestamp`.
From [http://portaudio.com/docs/v19-doxydocs/structPaStreamCallbackTimeInfo.html](http://portaudio.com/docs/v19-doxydocs/structPaStreamCallbackTimeInfo.html):

- `currentTime` (`current_time`): the time when the stream callback was
  invoked.
- `inputBufferAdcTime` (`input_buffer_adc_time`): the time when the first
  sample of the input buffer was captured at the ADC input.
- `outputBufferDacTime` (`output_buffer_dac_time`): the time when the
  first sample of the output buffer will output the DAC. (Always `0.0` for
  an input-only stream, which is what `taped` opens.)

Being a `NamedTuple`, an item is both a 5-tuple and an attribute-access
object, and it carries the usual `_fields`/`_asdict` helpers:

```pycon
>>> item = BufferItemOutput(1608336556178995, b'\x09\x00', 1, 1608336556271874, 0)
>>> item.timestamp
1608336556178995
>>> item[1]
b'\t\x00'
>>> item.time_info - item.timestamp  # chunk duration, in microseconds
92879
>>> item._fields
('timestamp', 'bytes', 'frame_count', 'time_info', 'status_flags')
```

The dates above are whole numbers only because they were written that way.
Off a live device they usually are not, and neither is the duration:

```pycon
>>> item = BufferItemOutput(1608336556178995.2, b'\x09\x00', 1, 1608336556271875.0, 0)
>>> item.time_info - item.timestamp
92879.75
```

#### bytes *: [bytes](_autosummary/taped.base.html.md#taped.base.BufferItemOutput.bytes)*

Alias for field number 1

#### frame_count *: [int](https://docs.python.org/3/builtins/functions.html#int)*

Alias for field number 2

#### status_flags *: [int](https://docs.python.org/3/builtins/functions.html#int)*

Alias for field number 4

#### time_info *: [int](https://docs.python.org/3/builtins/functions.html#int) | [float](https://docs.python.org/3/builtins/functions.html#float)*

Alias for field number 3

#### timestamp *: [int](https://docs.python.org/3/builtins/functions.html#int) | [float](https://docs.python.org/3/builtins/functions.html#float)*

Alias for field number 0

### *class* taped.base.BufferItems(input_device_index=None, sr=44100, sample_width=2, chk_size=4096, stream_buffer_size_s=60, verbose=False)

Bases: [`BaseBufferItems`](_autosummary/taped.base.html.md#taped.base.BaseBufferItems)

#### data_to_obj(data)

Return `x` unchanged.

### *class* taped.base.ByteChunks(input_device_index=None, sr=44100, sample_width=2, chk_size=4096, stream_buffer_size_s=60, verbose=False)

Bases: [`BufferItems`](_autosummary/taped.base.html.md#taped.base.BufferItems)

#### data_to_obj(data)

Return `x` unchanged.

### *class* taped.base.LiveWf(input_device_index=None, sr=44100, sample_width=2, chk_size=4096, stream_buffer_size_s=60, verbose=False)

Bases: [`WfChunks`](_autosummary/taped.base.html.md#taped.base.WfChunks)

#### *property* available_samples_in_buffer

Returns the actual max number of samples available.
This is maxlen \* chk_size when buffer is full.

#### post_iter(obj)

Return `x` unchanged.

### *class* taped.base.WfChunks(input_device_index=None, sr=44100, sample_width=2, chk_size=4096, stream_buffer_size_s=60, verbose=False)

Bases: [`ByteChunks`](_autosummary/taped.base.html.md#taped.base.ByteChunks)

Decode the byte chunks of `ByteChunks` into numerical waveform chunks.

The width used to decode is the `sample_width` the stream was actually
opened with. It is read through `Creek`’s delegation to the wrapped
stream, deliberately: a `sample_width` class attribute here would shadow
the constructed value, so a `WfChunks(sample_width=4)` would capture
32-bit frames and then decode them as 16-bit ones.

#### data_to_obj(data)

Return `x` unchanged.

### taped.base.audio_segment_to_buffer_item_output(segment)

Convert an `audiostream2py.AudioSegment` to a [`BufferItemOutput`](_autosummary/taped.base.html.md#taped.base.BufferItemOutput).

Note `time_info=segment.end_date` – see [`BufferItemOutput`](_autosummary/taped.base.html.md#taped.base.BufferItemOutput) for why
that field does not hold a PortAudio time-info dict.

* **Return type:**
  [`BufferItemOutput`](_autosummary/taped.base.html.md#taped.base.BufferItemOutput)

### taped.base.positive_slice_version(slice_, sliced_obj_len)

Returns a slice where negative start and stops are replaced with their positive correspondence.
This is because `itertools.islice` doesn’t accept negative entries, so we need to tell it
explicitly what we mean by -3 (we mean sliced_obj_len - 3).

```pycon
>>> positive_slice_version(slice(-7, -1, 3), 10)
slice(3, 9, 3)
>>> positive_slice_version(slice(2, -2), 7)
slice(2, 5, None)
```

What is further back than the first item starts at the first item, as for a list:

```pycon
>>> positive_slice_version(slice(-10, None), 7)
slice(0, None, None)
```


# _autosummary/taped.display.html.md

# taped.display

Display utilities for audio waveforms.

This module provides functions for visualizing and playing audio waveforms
in Jupyter notebooks and other Python environments. It relies on matplotlib
for visualization and IPython.display.Audio for playback.

Functions:
: getmodulename(obj, default=’’): Get the name of an object’s module.
  plot_wf(wf, sr=None, \*\*kwargs): Plot a waveform against time using matplotlib.
  disp_wf(wf, sr=44100, autoplay=False, wf_plot_func=plt.specgram):
  <br/>
  > Display a waveform visualization and return an Audio widget.
  <br/>
  play_wf(wf, sr=44100, autoplay=True): Play a waveform using IPython’s Audio widget.

#### NOTE
There appears to be an incomplete import statement in the module.

### Functions

| `disp_wf`(wf[, sr, autoplay, wf_plot_func])                                    |                                   |
|--------------------------------------------------------------------------------|-----------------------------------|
| [`getmodulename`](_autosummary/taped.display.html.md#taped.display.getmodulename)(obj[, default]) | Get name of module of object      |
| [`play_wf`](_autosummary/taped.display.html.md#taped.display.play_wf)(wf[, sr, autoplay])   | Play waveform using IPython Audio |
| `plot_wf`(wf[, sr])                                                            |                                   |

### taped.display.getmodulename(obj, default='')

Get name of module of object

### taped.display.play_wf(wf, sr=44100, autoplay=True)

Play waveform using IPython Audio


# _autosummary/taped.tools.html.md

# taped.tools

Recording and playback tools for audio data.

The main entry point is [`record()`](_autosummary/taped.tools.html.md#taped.tools.record), a one-call interface over the layered
`BufferItems -> ByteChunks -> WfChunks -> LiveWf` stack of [`taped.base`](_autosummary/taped.base.html.md#module-taped.base).
It records from a microphone and hands you back a waveform (a list of samples),
optionally bounded by a duration, optionally post-processed by an `egress`.

### Module Attributes

| [`SUPPORTED_SAMPLE_WIDTHS`](_autosummary/taped.tools.html.md#taped.tools.SUPPORTED_SAMPLE_WIDTHS)    | the device can be opened at that width *and* the decoder reads back what the device then sends.                 |
|-----------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------|
| [`DURATION_UNIT_TO_N_SAMPLES`](_autosummary/taped.tools.html.md#taped.tools.DURATION_UNIT_TO_N_SAMPLES) | Conversion of a `(duration, sample_rate)` pair to a number of samples, one entry per supported `duration_unit`. |

### Functions

| [`record`](_autosummary/taped.tools.html.md#taped.tools.record)([duration, duration_unit, sr, ...])   | Record audio and return waveform data.   |
|-----------------------------------------------------------------------------------------------|------------------------------------------|
| `record_some_sound`(save_to_file[, ...])                                                      |                                          |

### taped.tools.DURATION_UNIT_TO_N_SAMPLES *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[float](https://docs.python.org/3/builtins/functions.html#float), [int](https://docs.python.org/3/builtins/functions.html#int)], [int](https://docs.python.org/3/builtins/functions.html#int)]]* *= {'minutes': <function <lambda>>, 'samples': <function <lambda>>, 'seconds': <function <lambda>>}*

Conversion of a `(duration, sample_rate)` pair to a number of samples, one
entry per supported `duration_unit`. Adding a unit means adding an entry
here – no branching in `record` to edit.

### taped.tools.SUPPORTED_SAMPLE_WIDTHS *= (2, 3, 4)*

the device can be opened at
that width *and* the decoder reads back what the device then sends.

Two authorities have a say, and only one of them lives in this package: PyAudio
picks the *capture* format from the width, and
`taped.util.read_kwargs_for_sample_width` says how to *decode* the result.
A width only belongs here when the two agree – which is why this is derived
from the decode table but not defined by it alone. See
`taped.util.subtype_for_sample_width` for the capture side, and
`test_decode_subtype_matches_the_captured_format_at_every_width` for the
check that keeps them honest.

* **Type:**
  Sample widths (in bytes) that work end to end

### taped.tools.record(duration=None, \*, duration_unit='seconds', sr=44100, egress=None, ignore_exceptions=(<class 'KeyboardInterrupt'>, ), input_device_index=None, sample_width=2, chk_size=4096, stream_buffer_size_s=60, verbose=False)

Record audio and return waveform data.

Records from a microphone until `duration` worth of samples have been
collected, or – when `duration` is `None` – until interrupted. Any
exception listed in `ignore_exceptions` (`KeyboardInterrupt` by default)
ends the recording cleanly and the samples collected *so far* are returned;
every other exception propagates.

* **Parameters:**
  * **duration** ([`float`](https://docs.python.org/3/builtins/functions.html#float) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Length of recording. If None, records until interrupted.
  * **duration_unit** ([`Literal`](https://docs.python.org/3/library/typing.html#typing.Literal)[`'seconds'`, `'samples'`, `'minutes'`]) – Unit for duration (‘seconds’, ‘samples’, or ‘minutes’).
  * **sr** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Sample rate (Hz).
  * **egress** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Function to process the waveform before returning it, or a
    filepath (a string) to save the waveform to. When a filepath is
    given the waveform is still what is returned.
  * **ignore_exceptions** ([`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`type`](https://docs.python.org/3/builtins/functions.html#type)[[`BaseException`](https://docs.python.org/3/builtins/exceptions.html#BaseException)], [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]) – Exception types to catch and exit cleanly on,
    returning the partial waveform.
  * **input_device_index** ([`int`](https://docs.python.org/3/builtins/functions.html#int) | [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Index (or name) of the input device to record from.
    None uses the default device.
  * **sample_width** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Sample width in bytes. One of `SUPPORTED_SAMPLE_WIDTHS`.
    The dtype of the returned samples follows from the format PyAudio
    opens the device with at that width, which is not the obvious
    mapping: 2 gives int16, 3 gives float64, and 4 gives **float32**
    (PyAudio captures 4-byte samples as float32, not as int32).
  * **chk_size** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Number of frames read from the device per chunk.
  * **stream_buffer_size_s** ([`float`](https://docs.python.org/3/builtins/functions.html#float)) – How many seconds of audio the underlying stream
    buffer keeps (i.e. how far into the past it can see).
  * **verbose** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – Whether to print status messages (also silences the input
    device discovery printout).
* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)
* **Returns:**
  The recorded waveform (a list of samples), as processed by `egress`.

```pycon
>>> # Record 0.1 seconds of audio
>>> sample = record(0.1, verbose=False)
```


# _autosummary/taped.util.html.md

# taped.util

Utilities for audio processing and streaming in the taped package.

This module provides tools for:

- Converting between audio bytes and waveforms
- Managing audio input devices and streams
- Chunking data for efficient processing
- Working with audio formats and configurations

Main components:

- Audio format conversion: bytes_to_waveform, waveform_to_bytes
- Device management: find_a_default_input_device_index, ensure_source_input_device_index, list_recording_device_index_names
- Data chunking utilities: simple_chunker, rechunker, chunk_indices
- Constants for default audio parameters (DFLT_SR, DFLT_N_CHANNELS, etc.)

The module is designed to support audio recording, processing, and streaming operations
with a focus on customizable chunking and device handling.

Dependencies:

- numpy: For array manipulation
- soundfile: For audio file operations
- audiostream2py: For audio stream handling
  Utils for taped

```pycon
>>> # Example of working with audio data slices: Create a live waveform reader
>>> wf = LiveWf()
>>> # Get the last 1 second of audio (assuming 44100 sample rate)
>>> last_second = wf[-44100:]
>>> # Will be up to 44100 samples:
>>> len(last_second)
>>>
>>> # Example of converting between formats
>>> from audiostream2py import AudioSegment
>>> # Create a sample AudioSegment (this is just an example structure)
>>> segment = AudioSegment(
...     waveform=b'sample audio data',
...     start_date=1234567890.0,
...     end_date=1234567891.0,
...     frame_count=1000,
...     status_flags=0
... )
>>> # Convert to BufferItemOutput
>>> buffer_item = audio_segment_to_buffer_item_output(segment)
>>> buffer_item.timestamp == 1234567890.0
True
>>> buffer_item.bytes == b'sample audio data'
True
>>>
>>> # Example of positive_slice_version function
>>> positive_slice_version(slice(-5, None), 10)
slice(5, None, None)
>>> positive_slice_version(slice(3, 8, 2), 10)
slice(3, 8, 2)
```

### Module Attributes

| [`pa_format_to_subtype`](_autosummary/taped.util.html.md#taped.util.pa_format_to_subtype)         | The `soundfile` RAW subtype that losslessly represents each PortAudio sample format.   |
|-------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| [`read_kwargs_for_sample_width`](_autosummary/taped.util.html.md#taped.util.read_kwargs_for_sample_width) | How to decode a chunk of raw mic bytes, per sample width.                              |

### Functions

| [`bytes_to_waveform`](_autosummary/taped.util.html.md#taped.util.bytes_to_waveform)(b[, sr, n_channels, ...])       | Convert raw bytes to a numpy array cast to dtype                              |
|----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| [`bytes_to_waveform_old`](_autosummary/taped.util.html.md#taped.util.bytes_to_waveform_old)(b, sr, n_channels, ...)     | Convert raw bytes to a numpy array cast to dtype                              |
| [`chunk_indices`](_autosummary/taped.util.html.md#taped.util.chunk_indices)(chk_size[, chk_step, ...])          | Yields upper and integer lower bounds of integer size and step chunks.        |
| `ensure_source_input_device_index`([...])                                                          |                                                                               |
| `find_a_default_input_device_index`([verbose])                                                     |                                                                               |
| `find_a_device_index`([filt, dflt])                                                                |                                                                               |
| [`list_recording_device_index_names`](_autosummary/taped.util.html.md#taped.util.list_recording_device_index_names)()               | List (index, name) of available recording devices                             |
| [`rechunker`](_autosummary/taped.util.html.md#taped.util.rechunker)(chks, chunker)                          | Generate fixed sized non-overlapping chunks of an iterable of chunks.         |
| [`simple_chunker`](_autosummary/taped.util.html.md#taped.util.simple_chunker)(a, chk_size)                       | Generate fixed sized non-overlapping chunks of an iterable `a`.               |
| [`subtype_for_sample_width`](_autosummary/taped.util.html.md#taped.util.subtype_for_sample_width)(sample_width, \*[, ...]) | The `soundfile` subtype matching the format PyAudio *captures* at this width. |
| [`waveform_to_bytes`](_autosummary/taped.util.html.md#taped.util.waveform_to_bytes)(wf[, sr, sample_width])         | Convert raw bytes to a numpy array cast to dtype                              |

### taped.util.bytes_to_waveform(b, sr=44100, n_channels=1, sample_width=2)

Convert raw bytes to a numpy array cast to dtype

* **Parameters:**
  * **b** – bytes
  * **sr** – sample rate
  * **n_channels** – number of channels
  * **sample_width** – sample byte width [2, 3, 4]
* **Returns:**
  numpy.array or ints

### taped.util.bytes_to_waveform_old(b, sr, n_channels, sample_width, dtype='int16')

Convert raw bytes to a numpy array cast to dtype

#### WARNING
Superseded by [`bytes_to_waveform()`](_autosummary/taped.util.html.md#taped.util.bytes_to_waveform), and kept only for the scripts in
`taped/scrap`. Its `sample_width` table below is a *second* authority
on how to decode, and it disagrees with the capture side at width 4: the
device is opened as `paFloat32` there (see
[`subtype_for_sample_width()`](_autosummary/taped.util.html.md#taped.util.subtype_for_sample_width)), not as 32-bit PCM. Use
[`bytes_to_waveform()`](_autosummary/taped.util.html.md#taped.util.bytes_to_waveform) for anything reading from a live stream.

* **Parameters:**
  * **b** ([`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)) – bytes
  * **sr** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – sample rate
  * **n_channels** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – number of channels
  * **sample_width** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – sample byte width [2, 3, 4]
  * **dtype** – data type used by numpy, i.e. dtype=np.int16 is the same as dtype=’int16’
* **Return type:**
  `array`
* **Returns:**
  numpy.array

### taped.util.chunk_indices(chk_size, chk_step=None, start_idx=0, end_idx=None)

Yields upper and integer lower bounds of integer size and step chunks.

```pycon
>>> it = chunk_indices(5)
>>> next(it)
(0, 5)
>>> next(it)
(5, 10)
>>> list(chunk_indices(chk_size=5, chk_step=3, start_idx=0, end_idx=15))
[(0, 5), (3, 8), (6, 11), (9, 14)]
```

### taped.util.list_recording_device_index_names()

List (index, name) of available recording devices

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]]

### taped.util.pa_format_to_subtype *= {1: 'FLOAT', 4: 'PCM_24', 8: 'PCM_16', 16: 'PCM_S8', 32: 'PCM_U8'}*

The `soundfile` RAW subtype that losslessly represents each PortAudio sample
format. This is the bridge between the two authorities involved in a sample
width, which are *not* the same table:

- the **capture** side: PyAudio derives the stream format from the sample
  width (`pyaudio.get_format_from_width`), and
  `audiostream2py.BasePyAudioSourceReader` opens the input stream with
  exactly that format;
- the **decode** side: `soundfile` turns the resulting raw bytes back into
  numbers, given a subtype.

A disagreement between the two is silent – the bytes decode into numbers of
the wrong kind rather than raising – so they are pinned against each other by
a test rather than merely kept in sync by hand.

### taped.util.read_kwargs_for_sample_width *= {2: {'dtype': 'int16', 'format': 'RAW', 'subtype': 'PCM_16'}, 3: {'format': 'RAW', 'subtype': 'PCM_24'}, 4: {'dtype': 'float32', 'format': 'RAW', 'subtype': 'FLOAT'}}*

How to decode a chunk of raw mic bytes, per sample width. Every `subtype`
here must equal `subtype_for_sample_width(width)`: what we decode has to be
what the device was opened to capture.

|   width | capture format   | decoded as                                |
|---------|------------------|-------------------------------------------|
|       2 | `paInt16`        | `int16`                                   |
|       3 | `paInt24`        | `float64` (soundfile has no 24-bit dtype) |
|       4 | `paFloat32`      | `float32`                                 |

Width 1 (`paUInt8`/`paInt8`) is deliberately absent: soundfile offers no
8-bit dtype, so there is no lossless decode target. An entry here is a promise
that the whole capture-to-waveform path works at that width – it is what
`taped.tools.SUPPORTED_SAMPLE_WIDTHS` is derived from – so an untested
width does not get one.

### taped.util.rechunker(chks, chunker)

Generate fixed sized non-overlapping chunks of an iterable of chunks.
That is, the rechunker applies a chunker to an unraveled stream of chunks,
or more generally of iterables since they can be of varied sizes and types.

```pycon
>>> from functools import partial
>>> chunker = partial(simple_chunker, chk_size=3)
>>> chks = [[0], (1, 2, 3), [4, 5], iter((6, 7))]  # iterable of (different types of) iterables
>>> list(rechunker(chks, chunker))
[(0, 1, 2), (3, 4, 5)]
```

### taped.util.simple_chunker(a, chk_size)

Generate fixed sized non-overlapping chunks of an iterable `a`.

```pycon
>>> list(simple_chunker(range(7), 3))
[(0, 1, 2), (3, 4, 5)]
```

Most of the time, you’ll want to fix the parameters of the chunker like this:

```pycon
>>> from functools import partial
>>> chunker = partial(simple_chunker, chk_size=3)
>>> list(chunker(range(7)))
[(0, 1, 2), (3, 4, 5)]
```

Note, the type of the chunks is always tuples, but you can easily change that using `map`.
For example, to change the type to be list:

```pycon
>>> list(map(list, chunker(range(7))))
[[0, 1, 2], [3, 4, 5]]
```

```pycon
>>> a = range(6)
>>> list(simple_chunker(a, 3))
[(0, 1, 2), (3, 4, 5)]
>>> list(simple_chunker(a, 2))
[(0, 1), (2, 3), (4, 5)]
>>> list(simple_chunker(a, 1))
[(0,), (1,), (2,), (3,), (4,), (5,)]
```

### taped.util.subtype_for_sample_width(sample_width, `*`, unsigned=True)

The `soundfile` subtype matching the format PyAudio *captures* at this width.

Note that the width-to-format map is not the obvious one: 4 bytes is
**float32**, not a 32-bit integer format.

```pycon
>>> subtype_for_sample_width(2)
'PCM_16'
>>> subtype_for_sample_width(4)
'FLOAT'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### taped.util.waveform_to_bytes(wf, sr=44100, sample_width=2)

Convert raw bytes to a numpy array cast to dtype

* **Parameters:**
  * **wf** – iterable of ints
  * **sr** – sample rate
  * **n_channels** – number of channels
  * **sample_width** – sample byte width [2, 3, 4]
* **Returns:**
  bytes


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-24 05:32 UTC** from commit c595ef1 on branch master, for **taped 0.1.15** (from setup.cfg).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | c595ef1161f0bb4eeb2336a9166d013651e939be |
| Branch              | master                                   |
| Tags at this commit | 0.1.15                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/taped          |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/taped                                                                  |
| Run          | 51518180564                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 9c84e07d38a627f3bdc6fc9d97031c11d8126463 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #913146                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.1.15, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/i2mint/taped && cd taped
git checkout c595ef1161f0bb4eeb2336a9166d013651e939be
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


