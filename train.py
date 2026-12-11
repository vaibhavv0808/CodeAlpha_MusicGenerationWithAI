"""
Training script for the MusicLSTM model on preprocessed MIDI sequences.
"""

from __future__ import annotations

import argparse
import pickle
from pathlib import Path
from typing import Dict

from model import MusicLSTM  # configures Windows DLL paths before torch loads
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset


def load_processed_data(data_path: Path) -> Dict[str, object]:
    """Load preprocessed training arrays and vocabulary from disk."""
    if not data_path.exists():
        raise FileNotFoundError(
            f"Preprocessed dataset not found at '{data_path}'. "
            "Run preprocess.py first."
        )
    with open(data_path, "rb") as f:
        return pickle.load(f)


def train_model(
    data_path: Path,
    save_path: Path,
    epochs: int = 20,
    batch_size: int = 32,
    lr: float = 0.003,
    embed_dim: int = 128,
    hidden_dim: int = 256,
    num_layers: int = 2,
    dropout: float = 0.3,
) -> None:
    """Train MusicLSTM using CrossEntropyLoss and Adam, then save checkpoint."""
    data = load_processed_data(data_path)
    inputs_np = data["inputs"]
    targets_np = data["targets"]
    vocab_size = int(data["vocab_size"])
    sequence_length = int(data["sequence_length"])

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training MusicLSTM on device={device} | vocab_size={vocab_size} | samples={len(inputs_np)}")

    dataset = TensorDataset(
        torch.tensor(inputs_np, dtype=torch.long),
        torch.tensor(targets_np, dtype=torch.long),
    )
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    model = MusicLSTM(
        vocab_size=vocab_size,
        embed_dim=embed_dim,
        hidden_dim=hidden_dim,
        num_layers=num_layers,
        dropout=dropout,
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        total_correct = 0
        total_items = 0

        for batch_x, batch_y in dataloader:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)

            optimizer.zero_grad()
            logits, _ = model(batch_x)
            loss = criterion(logits, batch_y)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()

            batch_count = batch_y.size(0)
            total_loss += loss.item() * batch_count
            preds = torch.argmax(logits, dim=-1)
            total_correct += (preds == batch_y).sum().item()
            total_items += batch_count

        avg_loss = total_loss / max(1, total_items)
        accuracy = 100.0 * total_correct / max(1, total_items)
        print(f"Epoch [{epoch:02d}/{epochs:02d}] - Loss: {avg_loss:.4f} | Accuracy: {accuracy:.1f}%")

    save_path.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = {
        "model_state_dict": model.cpu().state_dict(),
        "note_to_int": data["note_to_int"],
        "int_to_note": data["int_to_note"],
        "vocab_size": vocab_size,
        "sequence_length": sequence_length,
        "embed_dim": embed_dim,
        "hidden_dim": hidden_dim,
        "num_layers": num_layers,
        "dropout": dropout,
        "style_sequences": data.get("style_sequences", {}),
    }
    torch.save(checkpoint, save_path)
    print(f"Saved trained model and vocabulary to {save_path}")


def main() -> None:
    """CLI entry point for training MusicLSTM."""
    parser = argparse.ArgumentParser(
        description="Train PyTorch MusicLSTM on preprocessed MIDI sequences."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path("data/processed_data.pkl"),
        help="Path to preprocessed pickle dataset.",
    )
    parser.add_argument(
        "--save_path",
        type=Path,
        default=Path("models/music_lstm.pt"),
        help="Destination path for saved PyTorch model checkpoint.",
    )
    parser.add_argument("--epochs", type=int, default=20, help="Number of training epochs.")
    parser.add_argument("--batch_size", type=int, default=32, help="Mini-batch size.")
    parser.add_argument("--lr", type=float, default=0.003, help="Adam learning rate.")
    parser.add_argument("--embed_dim", type=int, default=128, help="Token embedding size.")
    parser.add_argument("--hidden_dim", type=int, default=256, help="LSTM hidden dimension.")
    parser.add_argument("--num_layers", type=int, default=2, help="Number of LSTM layers.")
    parser.add_argument("--dropout", type=float, default=0.3, help="Dropout probability.")
    args = parser.parse_args()

    train_model(
        data_path=args.data,
        save_path=args.save_path,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        embed_dim=args.embed_dim,
        hidden_dim=args.hidden_dim,
        num_layers=args.num_layers,
        dropout=args.dropout,
    )


if __name__ == "__main__":
    main()
