"""Indexing a live waveform, without a microphone: it reads as a list of its samples does."""

from itertools import chain

import pytest

from taped.base import LiveWf


class Recorded:
    """What ``LiveWf.__getitem__`` reads: the buffered samples, then those yet to come."""

    __getitem__ = LiveWf.__getitem__

    def __init__(self, n_samples, *, is_running=True):
        self.samples = list(range(n_samples))
        self.available_samples_in_buffer = n_samples
        self.is_running = is_running

    def __iter__(self):
        def too_far():
            raise AssertionError("waits for samples that nobody asked for")
            yield

        coming = range(len(self.samples), len(self.samples) + 5)
        return (
            chain(self.samples, coming, too_far())
            if self.is_running
            else iter(self.samples)
        )


@pytest.mark.parametrize("is_running", [True, False])
@pytest.mark.parametrize("index", [0, 3, 9, -1, -2, -10])
def test_one_sample_is_a_list_of_one(index, is_running):
    wf = Recorded(10, is_running=is_running)
    assert wf[index] == [wf.samples[index]]


@pytest.mark.parametrize("is_running", [True, False])
@pytest.mark.parametrize(
    "slice_",
    [
        slice(-3, None),
        slice(-10, None),
        slice(-11, None),  # more than there is
        slice(-44100, None),
        slice(-44100, None, 2),
        slice(-44100, -2),
        slice(-5, -1, 2),
        slice(None, -4),
        slice(None, -44100),
        slice(-44100, 4),
        slice(2, 7),
        slice(0, 10, 3),
    ],
    ids=str,
)
def test_a_slice_is_that_of_the_list(slice_, is_running):
    wf = Recorded(10, is_running=is_running)
    assert wf[slice_] == wf.samples[slice_]


def test_samples_to_come_are_waited_for():
    assert Recorded(10)[8:12] == [8, 9, 10, 11]
    assert Recorded(10)[12] == [12]


def test_further_back_than_the_first_sample():
    with pytest.raises(IndexError, match="only 10 samples"):
        Recorded(10)[-11]
    with pytest.raises(IndexError, match="only 0 samples"):
        Recorded(0)[-1]
    assert Recorded(0)[-44100:] == []
