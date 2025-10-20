from datetime import date
import requests
import json
import matplotlib
import matplotlib.pyplot as plt
matplotlib.use('Agg')  # Use a non-interactive backend
import numpy as np
from matplotlib.ticker import MaxNLocator
from earthquakes import get_data, get_magnitude
import matplotlib.animation as animation
from datetime import datetime

# Optional cartopy import for coastlines. If unavailable, we'll fall back to a plain
# scatter plot and annotate that coastlines are not shown.
try:
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    _HAS_CARTOPY = True
except Exception:
    _HAS_CARTOPY = False


def get_year(earthquake):
    """Extract the year in which an earthquake happened."""
    timestamp = earthquake['properties']['time']
    # The time is given in a strange-looking but commonly-used format.
    # To understand it, we can look at the documentation of the source data:
    # https://earthquake.usgs.gov/data/comcat/index.php#time
    # Fortunately, Python provides a way of interpreting this timestamp:
    # (Question for discussion: Why do we divide by 1000?)
    year = date.fromtimestamp(timestamp/1000).year
    return year


# This is function you may want to create to break down the computations,
# although it is not necessary. You may also change it to something different.
def get_magnitudes_per_year(earthquakes):
    """Retrieve the magnitudes of all the earthquakes in a given year.
    
    Returns a dictionary with years as keys, and lists of magnitudes as values.
    """
    magnitudes_per_year = {}
    for earthquake in earthquakes:
        year = get_year(earthquake)
        magnitude = get_magnitude(earthquake)
        if year not in magnitudes_per_year:
            magnitudes_per_year[year] = []
        magnitudes_per_year[year].append(magnitude)
    return magnitudes_per_year

def plot_average_magnitude_per_year(earthquakes):
    """Plot the average magnitude of earthquakes per year."""
    magnitudes_per_year = get_magnitudes_per_year(earthquakes)
    years = sorted(magnitudes_per_year.keys())
    average_magnitudes = []
    for year in years:
        avg_magnitude = np.mean(magnitudes_per_year[year])
        average_magnitudes.append(avg_magnitude)
    plt.bar(years, average_magnitudes)
    plt.xlabel("Year")
    plt.ylabel("Average Magnitude")
    plt.title("Average Magnitude of Earthquakes per Year")
    #plt.show()
    plt.savefig("average_magnitude_per_year.png")


def plot_number_per_year(earthquakes):
    """Plot the number of earthquakes per year."""
    magnitudes_per_year = get_magnitudes_per_year(earthquakes)
    years = sorted(magnitudes_per_year.keys())
    number_of_earthquakes = [len(magnitudes_per_year[year]) for year in years]
    plt.bar(years, number_of_earthquakes)
    # Ensure y-axis shows integer tick values (counts should be integers)
    ax = plt.gca()
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    # Make sure x-axis ticks are the integer years
    plt.xlabel("Year")
    plt.ylabel("Number of Earthquakes")
    plt.title("Number of Earthquakes per Year")
    plt.savefig("earthquakes_per_year.png")


def get_datetime(earthquake):
    """Return a Python datetime for an earthquake's timestamp (ms since epoch)."""
    ts = earthquake['properties']['time'] / 1000.0
    return datetime.fromtimestamp(ts)


def plot_locations(earthquakes, year=None, bin_size=1.0, animate=False,
                   animate_by='year', out_file='earthquake_map.png'):
    """Create a longitude-latitude scatter of earthquakes with marginal histograms.

    Parameters
    - earthquakes: iterable of earthquake feature dicts (as in the USGS GeoJSON).
    - year: optional int to filter earthquakes to a single year.
    - bin_size: bin width in degrees for the marginal histograms (default 1.0).
    - animate: if True, produce an animation that progresses over time.
    - animate_by: 'year' or 'day' determines the animation step.
    - out_file: output filename (PNG for static, GIF/MP4 for animation).

    The function will try to draw coastlines using cartopy if available, otherwise
    it will draw a plain scatter and add a note that coastlines are unavailable.
    """
    # Prepare global arrays (all data) first so we can compute a consistent map
    # extent, bins and color scaling. This ensures that filtering by year only
    # affects which points are plotted, not the map background/layout.
    all_lons = []
    all_lats = []
    all_mags = []
    all_times = []
    for eq in earthquakes:
        dt = get_datetime(eq)
        coord = eq.get('geometry', {}).get('coordinates', [None, None])
        if coord is None or len(coord) < 2:
            continue
        lon, lat = coord[0], coord[1]
        mag = get_magnitude(eq) or 0.0
        all_lons.append(lon)
        all_lats.append(lat)
        all_mags.append(mag)
        all_times.append(dt)

    if len(all_lons) == 0:
        raise ValueError('No earthquake data available')

    all_lons = np.array(all_lons)
    all_lats = np.array(all_lats)
    all_mags = np.array(all_mags)
    all_times = np.array(all_times)

    # Now apply the optional year filter to determine which points to plot
    if year is not None:
        mask = np.array([t.year == int(year) for t in all_times])
    else:
        mask = np.ones_like(all_lons, dtype=bool)

    lons = all_lons[mask]
    lats = all_lats[mask]
    mags = all_mags[mask]
    times = all_times[mask]

    if len(lons) == 0:
        raise ValueError('No earthquake data to plot after filtering')

    # Size scaling for markers (make stronger quakes noticeably bigger)
    sizes = (mags.clip(min=0) ** 2) * 20 + 10

    # Figure layout: top histogram (longitude), main map, right histogram (latitude)
    fig = plt.figure(figsize=(12, 8))
    gs = fig.add_gridspec(2, 2, width_ratios=(4, 1), height_ratios=(1, 4),
                          hspace=0.05, wspace=0.05)
    ax_histx = fig.add_subplot(gs[0, 0])
    if _HAS_CARTOPY:
        ax_main = fig.add_subplot(gs[1, 0], projection=ccrs.PlateCarree())
    else:
        ax_main = fig.add_subplot(gs[1, 0])
    ax_histy = fig.add_subplot(gs[1, 1])

    # Main map: coastlines if available. Use the global extent from all data
    if _HAS_CARTOPY:
        ax_main.add_feature(cfeature.COASTLINE)
        # determine extent from all data with a small margin
        lon_margin = max(1.0, (all_lons.max() - all_lons.min()) * 0.05)
        lat_margin = max(1.0, (all_lats.max() - all_lats.min()) * 0.05)
        ax_main.set_extent([all_lons.min()-lon_margin, all_lons.max()+lon_margin,
                            all_lats.min()-lat_margin, all_lats.max()+lat_margin],
                           crs=ccrs.PlateCarree())
    else:
        ax_main.set_xlim(all_lons.min()-1, all_lons.max()+1)
        ax_main.set_ylim(all_lats.min()-1, all_lats.max()+1)
        ax_main.text(0.5, 0.95, 'Cartopy not available: coastlines not shown',
                     transform=ax_main.transAxes, ha='center', va='top', fontsize=9,
                     bbox=dict(facecolor='white', alpha=0.8, edgecolor='none'))

    # Scatter on main map
    # Color normalization should use the global magnitude range so the colorbar
    # is consistent between full-data and filtered plots.
    vmin = all_mags.min()
    vmax = all_mags.max()
    scatter = ax_main.scatter(lons, lats, s=sizes, c=mags, cmap='viridis',
                              vmin=vmin, vmax=vmax, alpha=0.7, edgecolors='k', linewidth=0.3,
                              transform=ccrs.PlateCarree() if _HAS_CARTOPY else None)
    cbar = fig.colorbar(scatter, ax=ax_main, orientation='vertical', pad=0.02)
    cbar.set_label('Magnitude')

    ax_main.set_xlabel('Longitude')
    ax_main.set_ylabel('Latitude')
    title = 'Earthquake locations'
    if year is not None:
        title += f' — {int(year)}'
    # Place the map title above the horizontal (longitude) histogram so it
    # appears at the top of the map layout instead of over the map axes.
    ax_histx.set_title(title, pad=8)

    # Marginal histograms
    # Longitude histogram on top
    # Compute histogram bins from the global longitude/latitude ranges so the
    # marginal histograms are comparable across filtered plots.
    lon_bins = np.arange(np.floor(all_lons.min()), np.ceil(all_lons.max()) + bin_size, bin_size)
    lon_counts, _ = np.histogram(lons, bins=lon_bins)
    ax_histx.bar(lon_bins[:-1], lon_counts, width=bin_size, align='edge', color='C0', edgecolor='k')
    ax_histx.set_xlim(ax_main.get_xlim())
    ax_histx.set_ylabel('Count')
    ax_histx.tick_params(axis='x', which='both', bottom=False, labelbottom=False)

    # Latitude histogram on the right (horizontal bars)
    lat_bins = np.arange(np.floor(all_lats.min()), np.ceil(all_lats.max()) + bin_size, bin_size)
    lat_counts, _ = np.histogram(lats, bins=lat_bins)
    # For barh we want the bin centers
    ax_histy.barh(lat_bins[:-1], lat_counts, height=bin_size, align='edge', color='C1', edgecolor='k')
    ax_histy.set_ylim(ax_main.get_ylim())
    ax_histy.set_xlabel('Count')
    ax_histy.tick_params(axis='y', which='both', left=False, labelleft=False)

    # Legend for marker sizes (example magnitudes)
    sample_mags = np.array([max(0.1, mags.min()), np.median(mags), mags.max()])
    sample_sizes = (sample_mags ** 2) * 20 + 10
    for sm, ss in zip(sample_mags, sample_sizes):
        ax_main.scatter([], [], s=ss, c='gray', alpha=0.7, edgecolors='k', linewidth=0.3,
                        label=f'M {sm:.1f}')
    ax_main.legend(title='Marker sizes', loc='lower left')

    fig.suptitle('Earthquakes — locations and marginal histograms', fontsize=14)
    # If we will animate, compute the maximum histogram counts across all
    # animation frames (using the filtered selection) so the histogram axes
    # use a consistent scale throughout the animation.
    if animate:
        if animate_by == 'year':
            periods_here = np.array([t.year for t in times])
        else:
            periods_here = np.array([t.date() for t in times])
        unique_periods_here = sorted(np.unique(periods_here))
        max_lon_count = 0
        max_lat_count = 0
        for p in unique_periods_here:
            maskp = (periods_here == p)
            if maskp.sum() == 0:
                continue
            lon_cnts, _ = np.histogram(lons[maskp], bins=lon_bins)
            lat_cnts, _ = np.histogram(lats[maskp], bins=lat_bins)
            if lon_cnts.size:
                max_lon_count = max(max_lon_count, lon_cnts.max())
            if lat_cnts.size:
                max_lat_count = max(max_lat_count, lat_cnts.max())
        # set a small margin
        ax_histx.set_ylim(0, max(1, max_lon_count) * 1.05)
        ax_histy.set_xlim(0, max(1, max_lat_count) * 1.05)

    if not animate:
        fig.savefig(out_file, bbox_inches='tight')
        plt.close(fig)
        return out_file

    # Animation: group times by year or day
    if animate_by not in ('year', 'day'):
        raise ValueError("animate_by must be 'year' or 'day'")

    # Determine available periods from the filtered times (so animation frames
    # only show periods present in the selection). Use year/day grouping.
    if animate_by == 'year':
        periods = np.array([t.year for t in times])
        unique_periods = sorted(np.unique(periods))
    else:
        periods = np.array([t.date() for t in times])
        unique_periods = sorted(np.unique(periods))

    # Prepare artists to update
    def update(frame_idx):
        p = unique_periods[frame_idx]
        if animate_by == 'year':
            mask = (periods == p)
            label = str(p)
        else:
            mask = (periods == p)
            label = p.isoformat()

        current_lons = lons[mask]
        current_lats = lats[mask]
        current_mags = mags[mask]
        current_sizes = (current_mags.clip(min=0) ** 2) * 20 + 10

        if len(current_lons) == 0:
            scatter.set_offsets(np.empty((0, 2)))
            scatter.set_sizes([])
            scatter.set_array(np.array([]))
        else:
            scatter.set_offsets(np.column_stack((current_lons, current_lats)))
            scatter.set_sizes(current_sizes)
            scatter.set_array(current_mags)

        # update histograms
        lon_counts, _ = np.histogram(current_lons, bins=lon_bins)
        for rect, h in zip(ax_histx.patches, lon_counts):
            rect.set_height(h)
        lat_counts, _ = np.histogram(current_lats, bins=lat_bins)
        for rect, w in zip(ax_histy.patches, lat_counts):
            rect.set_width(w)

        # Put the changing title above the horizontal histogram so it doesn't
        # overlap the map during the animation.
        ax_histx.set_title(f"Earthquake locations — {label}", pad=8)
        return scatter,

    anim = animation.FuncAnimation(fig, update, frames=len(unique_periods), blit=False)

    # Try to save as GIF (Pillow) first, fall back to MP4 if requested
    if out_file.lower().endswith('.gif'):
        try:
            anim.save(out_file, writer='pillow', fps=2)
            plt.close(fig)
            return out_file
        except Exception as e:
            plt.close(fig)
            raise RuntimeError('Animation saving failed; ensure ffmpeg or pillow is installed') from e
        



if __name__ == "__main__":
    # Get the data we will work with
    quakes = get_data()['features']

    # Plot the results - this is not perfect since the x axis is shown as real
    # numbers rather than integers, which is what we would prefer!
    plot_number_per_year(quakes)
    plt.clf()  # This clears the figure, so that we don't overlay the two plots
    plot_average_magnitude_per_year(quakes)
    plt.clf()
    plot_locations(quakes, bin_size=1.0, animate=False, out_file='earthquake_map_all.png')
    plt.clf()
    plot_locations(quakes, year=2015, bin_size=0.5, out_file='earthquake_map_2015.png')
    plt.clf()
    # Save as GIF (requires pillow)
    plot_locations(quakes, animate=True, animate_by='year', out_file='earthquake_by_year.gif')