"""Urdu diacritization — add harakat (short vowels) to Urdu text."""

from .constants import HARAQAT_LIST, NUM_HARAQAT
from .encoder import UrduEncoder
from .model import UrduDiacritModel
from .dataset import UrduDataset, collate_batch
from .evaluate import haraqat_der, ezafe_metrics

__version__ = "0.1.0"
