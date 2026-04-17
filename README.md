# HyperLogLog Cardinality Estimator

![Setup prompts](assets/1.png)

## Table of Contents

- [What it does](#what-it-does)
- [Background](#background)
- [How it works](#how-it-works)
- [Files](#files)
- [Precision parameter (b)](#precision-parameter-b)
- [Requirements](#requirements)
- [Running it](#running-it)
- [Notes](#notes)

## What it does

This program feeds a huge stream of data into a HyperLogLog estimator and demonstrates how well it can estimate the number of distinct elements, with a fraction of the memory that a more precise algorithm would require.

## Background

The original [HyperLogLog paper by Flajolet, Fusy, Gandouet and Meunier (2007)](https://doi.org/10.46298/dmtcs.3545) was the inspiration behind this project by proposing the algorithm used to estimate the cardinality of large datasets with a fixed error rate and constant memory consumption.

## How it works

As you execute the program it requests two items: the number of elements to stream, and the level of precision to be used. It then constructs a fake dataset with a fraction of duplicates randomly interspersed within, pushes each element in the set through a regular Python set (to count it to the very last element) and the HyperLogLog estimator (to approximate it), and displays you live statistics as it does so. It finally gives a summary of the two methods.

![Live streaming view](assets/2.png)

## Files

- `main.py` -- starting point, which glues it all together.
- `hyperloglog.py` -- the HyperLogLog code.
- `generator.py` -- constructs the synthetic stream containing controlled duplicates.
- `runner.py` -- reads down the stream and periodically provides statistics.
- `display.py` -- all terminal output, prompts and live progress.

## Precision parameter (b)

The parameter of precision determines the number of registers used by the estimator. An additional register will provide a more precise estimation at a slight cost in memory. The size of the memory footprint is constant no matter the number of elements you stream.

The typical error rate is given by:

$$\sigma \approx \frac{1.04}{\sqrt{m}}, \quad m = 2^b$$

where $m$ is the number of registers and $b$ is the precision parameter.

| b   | Registers | Memory | Typical error |
| --- | --------- | ------ | ------------- |
| 8   | 256       | 256 B  | ~3.25%        |
| 10  | 1024      | 1 KB   | ~1.63%        |
| 12  | 4096      | 4 KB   | ~0.81%        |
| 14  | 16384     | 16 KB  | ~0.41%        |

Its default is `b = 10` which is the starting point for most cases.

## Requirements

The project relies on `rich` for terminal display, and `mmh3` for hashing.

```
pip install rich mmh3
```

## Running it

```
python main.py
```

Specify the size of the stream and its precision, and view the live output.

![Final report](assets/3.png)

## Notes

Data is randomly created on each run. Approximately one quarter of the streamed elements are duplicates based on the same pool and therefore the actual unique count will always be less than the actual size of the stream. The complete set is just stored in the run to gauge the error; in a real application you would only require the HyperLogLog.
