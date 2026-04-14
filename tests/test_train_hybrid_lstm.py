# hybrid-quantum-language-models/tests/test_train_hybrid_lstm.py

from unittest.mock import patch, MagicMock, call

from hqml.training.train_hybrid_lstm import main
from hqml.config.constants import EPOCHS


def make_mock_corpus():
    """Returns a mock TextCorpus with a small vocab and split data."""
    mock_corpus = MagicMock()
    mock_corpus.vocab_size = 10
    mock_corpus.split.return_value = {
        'train': list(range(10)) * 20,
        'val': list(range(10)) * 5,
        'test': list(range(10)) * 5,
    }
    return mock_corpus


def test_main_calls_trainer_train_with_correct_epochs():
    """main() must pass the EPOCHS constant to trainer.train()."""
    mock_trainer = MagicMock()
    mock_corpus = make_mock_corpus()

    with patch('hqml.training.train_hybrid_lstm.TextCorpus', return_value=mock_corpus), \
         patch('hqml.training.train_hybrid_lstm.TextDataset'), \
         patch('hqml.training.train_hybrid_lstm.build_dataloader'), \
         patch('hqml.training.train_hybrid_lstm.HybridCharLSTM'), \
         patch('hqml.training.train_hybrid_lstm.Evaluator'), \
         patch('hqml.training.train_hybrid_lstm.torch'), \
         patch('hqml.training.train_hybrid_lstm.json'), \
         patch('hqml.training.train_hybrid_lstm.Trainer', return_value=mock_trainer):

        main()

    assert mock_trainer.train.call_count == 2
    mock_trainer.train.assert_any_call(EPOCHS)


def test_main_creates_trainer_with_model_and_loaders():
    """main() must construct a Trainer passing model, both loaders, and optimizer."""
    mock_trainer = MagicMock()
    mock_corpus = make_mock_corpus()
    mock_model = MagicMock()
    mock_train_loader = MagicMock()
    mock_val_loader = MagicMock()

    def fake_build_dataloader(dataset, batch_size, shuffle):
        return mock_train_loader if shuffle else mock_val_loader

    with patch('hqml.training.train_hybrid_lstm.TextCorpus', return_value=mock_corpus), \
         patch('hqml.training.train_hybrid_lstm.TextDataset'), \
         patch('hqml.training.train_hybrid_lstm.build_dataloader', side_effect=fake_build_dataloader), \
         patch('hqml.training.train_hybrid_lstm.HybridCharLSTM', return_value=mock_model), \
         patch('hqml.training.train_hybrid_lstm.Evaluator'), \
         patch('hqml.training.train_hybrid_lstm.torch'), \
         patch('hqml.training.train_hybrid_lstm.json'), \
         patch('hqml.training.train_hybrid_lstm.Trainer', return_value=mock_trainer) as MockTrainer:

        main()

    args = MockTrainer.call_args[0]
    # First argument must be the HybridCharLSTM model instance
    assert args[0] is mock_model
    # Second and third arguments must be the train and val dataloaders
    assert args[1] is mock_train_loader
    assert args[2] is mock_val_loader


def test_main_uses_corpus_vocab_size_for_model():
    """HybridCharLSTM must be initialised with the vocab size from the corpus."""
    mock_trainer = MagicMock()
    mock_corpus = make_mock_corpus()

    with patch('hqml.training.train_hybrid_lstm.TextCorpus', return_value=mock_corpus), \
         patch('hqml.training.train_hybrid_lstm.TextDataset'), \
         patch('hqml.training.train_hybrid_lstm.build_dataloader'), \
         patch('hqml.training.train_hybrid_lstm.Evaluator'), \
         patch('hqml.training.train_hybrid_lstm.torch'), \
         patch('hqml.training.train_hybrid_lstm.json'), \
         patch('hqml.training.train_hybrid_lstm.Trainer', return_value=mock_trainer), \
         patch('hqml.training.train_hybrid_lstm.HybridCharLSTM') as MockLSTM:

        main()

    MockLSTM.assert_any_call(mock_corpus.vocab_size, encoding_type="angle")
    MockLSTM.assert_any_call(mock_corpus.vocab_size, encoding_type="amplitude")
