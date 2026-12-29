"""Causal dilated convolutions with attention pooling. Outputs three ordered quantiles of remaining life."""
import torch
from torch import nn
import torch.nn.functional as F

QUANTILES = (0.05, 0.5, 0.95)


class Block(nn.Module):
    def __init__(self, c, dilation, drop):
        super().__init__()
        self.pad = 2 * dilation
        self.a, self.b = nn.Conv1d(c, c, 3, dilation=dilation), nn.Conv1d(c, c, 3, dilation=dilation)
        self.na, self.nb, self.drop = nn.GroupNorm(1, c), nn.GroupNorm(1, c), nn.Dropout(drop)

    def forward(self, x):
        h = self.drop(F.gelu(self.na(self.a(F.pad(x, (self.pad, 0))))))
        return x + self.drop(F.gelu(self.nb(self.b(F.pad(h, (self.pad, 0))))))


class LifeNet(nn.Module):
    def __init__(self, features, channels=48, drop=0.15):
        super().__init__()
        self.inp = nn.Conv1d(features, channels, 1)
        self.blocks = nn.Sequential(*[Block(channels, d, drop) for d in (1, 2, 4, 8)])
        self.att = nn.Conv1d(channels, 1, 1)
        self.head = nn.Sequential(nn.Linear(channels * 2, 64), nn.GELU(), nn.Dropout(drop), nn.Linear(64, 3))

    def forward(self, x):                                   # x: batch, time, features (last one is the mask)
        mask = x[..., -1]
        h = self.blocks(self.inp(x.transpose(1, 2)))
        w = torch.softmax(self.att(h).squeeze(1).masked_fill(mask == 0, -1e4), -1)
        o = self.head(torch.cat([(h * w.unsqueeze(1)).sum(-1), h[..., -1]], -1))
        mid = o[:, 1]                                       # quantiles cannot cross by construction
        return torch.stack([mid - F.softplus(o[:, 0]), mid, mid + F.softplus(o[:, 2])], -1)


def pinball(pred, y):
    q = pred.new_tensor(QUANTILES)
    e = y.unsqueeze(-1) - pred
    return torch.maximum(q * e, (q - 1) * e).sum(-1).mean()
