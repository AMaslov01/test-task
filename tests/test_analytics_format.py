from app.repositories.analytics import format_stats


def test_format_stats_converts_flat_row_to_api_shape() -> None:
    row = {
        "count": 2,
        "x_min": 1,
        "x_max": 3,
        "x_sum": 4,
        "x_median": 2,
        "y_min": 4,
        "y_max": 6,
        "y_sum": 10,
        "y_median": 5,
        "z_min": 7,
        "z_max": 9,
        "z_sum": 16,
        "z_median": 8,
    }

    assert format_stats(row) == {
        "count": 2,
        "x": {"min": 1.0, "max": 3.0, "sum": 4.0, "median": 2.0},
        "y": {"min": 4.0, "max": 6.0, "sum": 10.0, "median": 5.0},
        "z": {"min": 7.0, "max": 9.0, "sum": 16.0, "median": 8.0},
    }
