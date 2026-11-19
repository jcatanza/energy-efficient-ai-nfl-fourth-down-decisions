Hi all,

Ian asked the team to measure energy per decision where feasible. CodeCarbon (https://codecarbon.io/) is a free, open-source Python package that may serve (MIT license; version 3.3.2, released 23 October 2026). While code runs, it reports the electricity that the computer's graphics card, processor and memory use.

What it measures, and what it only estimates:

- It measures the graphics card's energy from the card's own counter, on NVIDIA cards such as Colab's L4 and A100.
- It measures the processor's energy only where the operating system lets programs read the processor's energy counters. Elsewhere, it estimates that energy from the processor's load and rated power. Its documentation puts this estimate anywhere from half the real power to nearly three times it.
- It always estimates the memory's energy.
- Its documentation reports no check of any of these figures against a meter at the wall socket.

It cannot see the computers that answer the study's OpenRouter calls. On an Apple Silicon MacBook, it gives only estimates.

How the study would use it:

1. On Colab, it would run beside the study's monitor, which reads the card's power once a second. Both read the card through NVIDIA's driver. So the comparison can catch gaps in the monitor's sampling, but not errors in the card's sensor.
2. It would run in offline mode, which skips its network lookup of the computer's location.
3. The paper would report the card's energy per decision as measured. It would label the processor and memory figures as estimates, unless the run log shows a measured processor reading. The paper includes these figures only if they prove useful.
4. For the OpenRouter models, the paper would keep reporting tokens, cost and latency, with no energy figure. This follows Ian's rule: report hardware and run time rather than invent energy estimates.

The next Colab run can try it. It needs one install line and no extra model calls.

Joseph
