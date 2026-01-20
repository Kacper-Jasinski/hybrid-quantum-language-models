from hqml.data.prepare_dataset import TextDataset

def main():
    dataset = TextDataset()

    # Testing 3 first samples
    for idx in range(3):
        x, y = dataset[idx]

        print(f"\n=== SAMPLE {idx} ===")
        print("x (tokens):", x.tolist())
        print("y (tokens):", y.tolist())

        # Decode x and y to text using dataset vocab
        x_decoded = "".join(dataset.itos[i] for i in x.tolist())
        y_decoded = "".join(dataset.itos[i] for i in y.tolist())

        print("x (text):", repr(x_decoded))
        print("y (text):", repr(y_decoded))

        # Logical test
        assert x_decoded[1:] == y_decoded[:-1], "y is not shifted by 1 relative to x."

    print("\nTest __getitem__ finished successfully.")


if __name__ == "__main__":
    main()