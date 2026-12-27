import runpy
import sys

import numpy as np
import pytest


def load_stage(model, tmp_path, monkeypatch):
    np.savez_compressed(tmp_path / "reduced_model.npz", model)
    monkeypatch.setattr(sys, "argv", ["stage-03", str(tmp_path), str(tmp_path)])
    return runpy.run_module("airway.tree_extraction.bfs_distance_method")


@pytest.mark.parametrize("axis", range(3))
def test_skeleton_can_reach_last_voxel(axis, tmp_path, monkeypatch):
    model = np.zeros((5, 5, 5), dtype=np.uint8)
    np.moveaxis(model, axis, 0)[:, 2, 2] = 1
    stage = load_stage(model, tmp_path, monkeypatch)

    visited = stage["traverse_skeleton"]()

    assert len(visited) == 5
    assert all(0 <= point[axis] < 5 for point in visited)


@pytest.mark.parametrize("start, other", [(0, 4), (4, 0)])
def test_distance_stops_at_volume_boundary(start, other, tmp_path, monkeypatch):
    model = np.zeros((5, 3, 3), dtype=np.uint8)
    model[start, 1, 1] = model[other, 1, 1] = 1
    stage = load_stage(model, tmp_path, monkeypatch)

    mask = stage["get_distance_in_model_from_skeleton"]({(start, 1, 1): 7})

    assert mask[start, 1, 1] == 7
    assert mask[other, 1, 1] == 0
