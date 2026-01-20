from hqml.config.constants import PROCESSED_CORPUS_PATH, ENCODING
from hqml.data.prepare_dataset import TextDataset



def main():
    dataset = TextDataset()

    # Load text
    sample_text = dataset._load_text(
        PROCESSED_CORPUS_PATH, ENCODING
    )[:300]

    # Encode and decode using dataset vocab
    encoded = dataset._encode(sample_text)
    decoded = "".join(dataset.itos[idx] for idx in encoded.tolist())

    print("Original text: ")
    print(repr(sample_text))
    print("\nAfter encoding -> decoding")
    print(repr(decoded))

    print("\nAre two text the same?:", sample_text == decoded)


if __name__ == "__main__":
    main()
