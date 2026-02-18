"""create virtual environment have package dependencies"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from psychrochart import PsychroChart
import psychrolib
import webbrowser
import pandas as pd

def get_epw_data(epw_file_path):
    """Reads an EPW file and creates a Pandas DataFrame with dry bulb temperature,
    relative humidity, and pressure and create an absolute humidity column. The EPW (EnergyPlus Weather) file columns
    used are:

    1.  Year
    2.  Month
    3.  Day
    4.  Hour
    5.  Minute
    6.  Data Source and Uncertainty Flags
    7.  Dry Bulb Temperature
    8.  Dew Point Temperature
    9.  Relative Humidity
    10. Atmospheric Station Pressure


    Args:
        epw_file_path (str): The path to the EPW file.

    Returns:
        pandas.DataFrame: A DataFrame containing the selected weather data.
    """

    # Explicitly set the unit system before calling GetUnitSystem
    psychrolib.SetUnitSystem(psychrolib.SI)

    # Read the EPW file, skipping header lines
    with open(epw_file_path, 'r') as f:
        lines = f.readlines()[8:]  # Skip the first 8 header lines

    # Extract the data
    data = []
    for line in lines:
        values = line.strip().split(',')
        try:
            dry_bulb_temp = float(values[6])  # Dry-bulb temperature (column 7)
            relative_humidity = float(values[8]) # Relative humidity (column 9)
            pressure = float(values[9])  # Pressure (column 10)
            data.append([dry_bulb_temp, relative_humidity, pressure])
        except (IndexError, ValueError):
            # Handle potential errors if data is missing or invalid
            pass  # Or you could log the error or fill with a default value

    # Create the DataFrame
    df = pd.DataFrame(data, columns=['DBT', 'RH', 'P'])

    return df

def main(epw_file_path1, epw_file_path2, epw_file_path3, chart_style):
    """Plots EPW data on a psychrometric chart."""
    label1 = os.path.splitext(os.path.basename(epw_file_path1))[0]
    label2 = os.path.splitext(os.path.basename(epw_file_path2))[0]
    label3 = os.path.splitext(os.path.basename(epw_file_path3))[0]

    # Create the psychrometric chart with the custom style
    chart = PsychroChart.create(chart_style)

    # plot passivhaus comfort region
    points_comfort = {
        'point_1': (20, 30),
        'point_2': (25, 30),
        'point_3': (20, 60),
        'point_4': (25, 60),
    }

    interior_zones = [
        # Zone 1:
        (['point_1', 'point_2','point_3','point_4'],  # list of points
            {"color": 'darkgreen', "lw": 0},             # line style
            {"color": 'darkgreen', "lw": 0}),            # filling style
    ]

    chart.plot_points_dbt_rh(points_comfort, convex_groups=interior_zones)

    # plot three weather data sets (EPW3 first/bottom, EPW2 middle, EPW1 top)
    weather_df3 = get_epw_data(epw_file_path3)
    t_array3 = weather_df3['DBT'].tolist()
    rh_array3 = weather_df3['RH'].tolist()
    points3={label3: (t_array3, rh_array3)}

    chart.plot_points_dbt_rh(
        points3,
        scatter_style={'s': 5, 'alpha': 0.5, 'color': 'red'}
        )

    weather_df2 = get_epw_data(epw_file_path2)
    t_array2 = weather_df2['DBT'].tolist()
    rh_array2 = weather_df2['RH'].tolist()
    points2={label2: (t_array2, rh_array2)}

    chart.plot_points_dbt_rh(
        points2,
        scatter_style={'s': 5, 'alpha': 0.5, 'color': 'darkorange'}
        )

    weather_df1 = get_epw_data(epw_file_path1)
    t_array1 = weather_df1['DBT'].tolist()
    rh_array1 = weather_df1['RH'].tolist()
    points1={label1: (t_array1, rh_array1)}

    chart.plot_points_dbt_rh(
        points1,
        scatter_style={'s': 5, 'alpha': 0.5, 'color': 'blue'}
        )
    
    # Add a legend for EPW datasets
    epw_handles = [
        mpatches.Patch(color='blue',       label=label1),
        mpatches.Patch(color='darkorange', label=label2),
        mpatches.Patch(color='red',        label=label3),
    ]
    chart.axes.legend(handles=epw_handles, loc="upper left")
 
    # Generate and save the chart
    svg_data = chart.make_svg()
    file_path = 'epw_data_chart.svg'
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(svg_data)

    print(f"EPW data chart saved to {file_path}")
    webbrowser.open(file_path)

if __name__ == "__main__":

    custom_style =  {
      "figure": {
        "title":          "Psychrometric Chart (sea level)",
        "x_label":        "DRY-BULB TEMPERATURE, °C",
        "y_label":        "HUMIDITY RATIO $w, g_w / kg_{da}$",
        "x_axis":         {"color": [0.0, 0.0, 0.0], "linewidth": 1.5, "linestyle": "-"},
        "x_axis_labels":  {"color": [0.0, 0.0, 0.0], "fontsize": 8},
        "x_axis_ticks":   {"direction": "out", "color": [0.0, 0.0, 0.0]},
        "y_axis":         {"color": [0.0, 0.0, 0.0], "linewidth": 1.5, "linestyle": "-" },
        "y_axis_labels":  {"color": [0.0, 0.0, 0.0], "fontsize": 8},
        "y_axis_ticks":   {"direction": "out","color": [0.0, 0.0, 0.0]},
        "partial_axis":   False,
        "position":       [0.025, 0.075, 0.925, 0.875]},
      "limits":           {"range_temp_c": [0, 50],"range_humidity_g_kg": [0, 30],"altitude_m": 0,"step_temp": 1.0},
      "saturation":       {"color": [0.0, 0.0, 0.0], "linewidth": 2.0,  "linestyle": "-"},
      "constant_rh":      {"color": [0.0, 0.5, 0.5], "linewidth": 1.0,  "linestyle": "-"},
      "constant_v":       {"color": [0.0, 0.0, 0.0], "linewidth": 0.5,  "linestyle": "-"},
      "constant_h":       {"color": [0.0, 0.0, 0.0], "linewidth": 0.75, "linestyle": "-"},
      "constant_wet_temp":{"color": [0.0, 0.0, 0.0], "linewidth": 1.0,  "linestyle": "-"},
      "constant_dry_temp":{"color": [0.0, 0.0, 0.0], "linewidth": 0.25, "linestyle": "-"},
      "constant_humidity":{"color": [0.0, 0.0, 0.0], "linewidth": 0.25, "linestyle": "-"},
      "chart_params": {
          "with_constant_rh":       True,
          "constant_rh_curves":     [10, 20, 30, 40, 50, 60, 70, 80, 90],
          "constant_rh_labels":     [20, 40, 60, 80],
          "with_constant_v":        True,
          "constant_v_step":        0.01,
          "range_vol_m3_kg":        [0.78, 0.96],
          "with_constant_h":        True,
          "constant_h_step":        10,
          "range_h":                [10, 130],
          "with_constant_wet_temp": True,
          "constant_wet_temp_step": 1,
          "range_wet_temp":         [-10, 35],
          "constant_wet_temp_labels": [0, 5, 10, 15, 20, 25, 30],
          "with_constant_dry_temp": True,
          "constant_temp_step":     1,
          "with_constant_humidity": True,
          "constant_humid_step":    0.5,
          "with_zones":             False
      }
    }

    style = 'ashrae' # input options none, 'ashrae', custom_style
    epw_file_path1 = '21_CZ0609_ME_NH16_TMY.epw'
    epw_file_path2 = '21_CZ0609_ME_NH16_RMY_RCP85_2050.epw'  # Replace with your EPW file path
    epw_file_path3 = '21_CZ0609_ME_NH16_RMY_RCP85_2070.epw'  # Replace with your third EPW file path

    main(epw_file_path1, epw_file_path2, epw_file_path3, style)
