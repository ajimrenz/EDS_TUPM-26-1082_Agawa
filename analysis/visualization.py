"""Static and controlled browser-compatible visualizations."""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt
import plotly.graph_objects as go


LABELS = [
    'ETo (mm/day)',
    'Temperature (°C)',
    'Humidity (%)',
    'Solar radiation (MJ/m²/day)',
    'Wind speed (m/s)'
]

GREEN = '#23734d'


def generate_visualizations(df, corr, root):

    def save(fig, name):
        fig.tight_layout()
        fig.savefig(
            root / 'static' / name,
            dpi=220,
            bbox_inches='tight',
            pil_kwargs={'optimize': True}
        )
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(
        df.eto_mm,
        bins='auto',
        color=GREEN,
        edgecolor='white'
    )
    ax.set(
        xlabel=LABELS[0],
        ylabel='Daily observations',
        title='Distribution of daily reference evapotranspiration'
    )
    save(fig, 'histogram.png')

    fig, ax = plt.subplots(figsize=(8, 6))
    a = corr.to_numpy()
    im = ax.imshow(a, vmin=-1, vmax=1, cmap='RdBu_r')

    ax.set_xticks(
        range(len(LABELS)),
        LABELS,
        rotation=35,
        ha='right'
    )
    ax.set_yticks(range(len(LABELS)), LABELS)

    for i in range(len(LABELS)):
        for j in range(len(LABELS)):
            ax.text(
                j,
                i,
                f'{a[i,j]:.2f}' if np.isfinite(a[i,j]) else 'N/A',
                ha='center',
                va='center',
                color='white' if np.isfinite(a[i,j]) and abs(a[i,j]) > .65 else 'black'
            )

    fig.colorbar(im, ax=ax, label='Pearson r')
    ax.set_title('Meteorological correlation matrix')
    save(fig, 'heatmap.png')

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.boxplot([
        df.loc[df.season.eq(s), 'eto_mm']
        for s in ['Summer', 'Winter']
    ])
    ax.set_xticks([1, 2], ['Summer (JJA)', 'Winter (DJF)'])
    ax.set(
        ylabel=LABELS[0],
        title='Seasonal reference evapotranspiration'
    )
    save(fig, 'boxplot.png')

    periods = list(df.date.dt.to_period('M').unique())
    idx = pd.date_range(
        df.date.min(),
        df.date.max(),
        freq='D'
    )
    series = df.set_index('date').eto_mm.reindex(idx)

    def controls(fig, frames, title, xaxis, yaxis):
        fig.frames = frames

        fig.update_layout(
            title=title,
            template='plotly_white',
            xaxis=xaxis,
            yaxis=yaxis,
            margin=dict(l=65, r=30, t=75, b=115),
            height=480,
            updatemenus=[
                dict(
                    type='buttons',
                    direction='left',
                    x=0,
                    y=-.20,
                    buttons=[
                        dict(
                            label='Play',
                            method='animate',
                            args=[
                                None,
                                dict(
                                    frame=dict(
                                        duration=450,
                                        redraw=True
                                    ),
                                    transition=dict(duration=0),
                                    fromcurrent=True
                                )
                            ]
                        ),
                        dict(
                            label='Pause',
                            method='animate',
                            args=[
                                [None],
                                dict(
                                    mode='immediate',
                                    frame=dict(
                                        duration=0,
                                        redraw=False
                                    ),
                                    transition=dict(duration=0)
                                )
                            ]
                        )
                    ]
                )
            ],
            sliders=[
                dict(
                    active=0,
                    currentvalue=dict(prefix='Month: '),
                    pad=dict(t=25),
                    steps=[
                        dict(
                            label=f.name,
                            method='animate',
                            args=[
                                [f.name],
                                dict(
                                    mode='immediate',
                                    frame=dict(
                                        duration=0,
                                        redraw=True
                                    ),
                                    transition=dict(duration=0)
                                )
                            ]
                        )
                        for f in frames
                    ]
                )
            ]
        )

        return fig

    def trend(p):
        a = series.loc[:p.end_time]

        return go.Scatter(
            x=a.index,
            y=a.to_numpy(),
            mode='lines+markers',
            marker=dict(size=3),
            line=dict(color=GREEN),
            connectgaps=False,
            name='Daily ETo'
        )

    def bounds(a):
        lo, hi = float(a.min()), float(a.max())
        pad = max((hi - lo) * .05, .1)

        return [lo - pad, hi + pad]

    frames = [
        go.Frame(name=str(p), data=[trend(p)])
        for p in periods
    ]

    f = controls(
        go.Figure(data=[trend(periods[0])]),
        frames,
        'Daily ETo: cumulative monthly reveal',
        dict(
            title='Date',
            range=[idx.min(), idx.max()]
        ),
        dict(
            title=LABELS[0],
            range=bounds(df.eto_mm)
        )
    )

    f.write_html(
        root / 'animations' / 'trend.html',
        include_plotlyjs=True,
        full_html=True,
        auto_play=False
    )

    def scatter(p):
        a = df[df.date.dt.to_period('M').eq(p)]

        return go.Scatter(
            x=a.temp_c,
            y=a.eto_mm,
            mode='markers',
            marker=dict(
                color=GREEN,
                size=8,
                opacity=.75
            ),
            text=a.date.dt.strftime('%Y-%m-%d'),
            hovertemplate='%{text}<br>T: %{x} °C<br>ETo: %{y} mm/day<extra></extra>'
        )

    frames = [
        go.Frame(name=str(p), data=[scatter(p)])
        for p in periods
    ]

    f = controls(
        go.Figure(data=[scatter(periods[0])]),
        frames,
        'Monthly temperature and ETo observations',
        dict(
            title=LABELS[1],
            range=bounds(df.temp_c)
        ),
        dict(
            title=LABELS[0],
            range=bounds(df.eto_mm)
        )
    )

    f.write_html(
        root / 'animations' / 'monthly.html',
        include_plotlyjs=True,
        full_html=True,
        auto_play=False
    )