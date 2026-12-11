"""
PyTorch LSTM neural network architecture for symbolic music generation.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional, Tuple


def _configure_windows_dll_paths() -> None:
    """Ensure virtual-env Windows VC++ runtime DLLs are discoverable by PyTorch."""
    if sys.platform == "win32" and hasattr(os, "add_dll_directory"):
        exe_dir = Path(sys.executable).resolve().parent
        for candidate in (exe_dir, exe_dir.parent):
            if candidate.is_dir():
                os.add_dll_directory(str(candidate))


_configure_windows_dll_paths()

import torch
import torch.nn as nn


class MusicLSTM(nn.Module):
    """Sequence-to-next-token LSTM model for note and chord generation.

    Architecture:
        Embedding -> 2-layer LSTM (with Dropout) -> Dropout -> Linear output logits
    """

    def __init__(
        self,
        vocab_size: int,
        embed_dim: int = 128,
        hidden_dim: int = 256,
        num_layers: int = 2,
        dropout: float = 0.3,
    ) -> None:
        super().__init__()
        self.vocab_size = vocab_size
        self.embed_dim = embed_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.dropout_rate = dropout

        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.lstm = nn.LSTM(
            input_size=embed_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0.0,
            batch_first=True,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim, vocab_size)

    def forward(
        self,
        x: torch.Tensor,
        hidden: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
    ) -> Tuple[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]:
        """Run forward pass and return next-token logits and updated hidden state."""
        embedded = self.embedding(x)
        lstm_out, hidden = self.lstm(embedded, hidden)
        last_step = self.dropout(lstm_out[:, -1, :])
        logits = self.fc(last_step)
        return logits, hidden
