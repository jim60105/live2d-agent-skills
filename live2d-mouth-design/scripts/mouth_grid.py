"""Make a local SVG tracing proof from trusted, already registered PNG crops."""

import argparse
from base64 import b64encode
from pathlib import Path
from struct import unpack


def read_png(path):
    data = path.read_bytes()
    # Check framing and dimensions only. Leave decoding to the drawing tool.
    if not (data.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR')
            and len(data) >= 45 and data.endswith(b'\x00\x00\x00\x00IEND\xaeB`\x82')):
        raise ValueError(f'Expected a complete PNG file: {path}')
    size = unpack('>II', data[16:24])
    if not all(size):
        raise ValueError(f'Empty PNG dimensions: {path}')
    return size, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('output', type=Path, help='New SVG file, never overwritten')
    parser.add_argument('--candidate', type=Path, help='PNG with identical crop bounds and scale')
    parser.add_argument('--origin', type=int, nargs=2, default=(0, 0), metavar=('X', 'Y'),
                        help='Top-left crop edge in full-canvas pixels')
    parser.add_argument('--step', type=int, default=8, help='Grid spacing in pixels')
    args = parser.parse_args()
    if args.step <= 0:
        parser.error('Grid spacing must be positive')
    if args.output.suffix.lower() != '.svg':
        parser.error('Choose a new .svg output path')
    try:
        size, source = read_png(args.reference)
        layers = [('reference', 1, source)]
        if args.candidate:
            other_size, candidate = read_png(args.candidate)
            if size != other_size:
                parser.error('PNG dimensions differ; export both from the same crop')
            layers.append(('candidate', 0.5, candidate))
        x, y = args.origin
        w, h = size
        d = args.step
        bounds = f'x="{x}" y="{y}" width="{w}" height="{h}"'
        output = args.output.open('x', encoding='utf-8')
    except (OSError, ValueError) as error:
        parser.error(str(error))
    try:
        with output:
            output.write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                         f'width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">\n')
            for name, opacity, data in layers:
                output.write(f'<image id="{name}" {bounds} opacity="{opacity}" '
                             f'xlink:href="data:image/png;base64,{b64encode(data).decode("ascii")}"/>\n')
            output.write(f'<defs><pattern id="cells" width="{d}" height="{d}" patternUnits="userSpaceOnUse">'
                         f'<rect width="{d}" height="{d}" fill="none" stroke="#009dbb" stroke-width="0.6"/>'
                         f'</pattern></defs>\n<rect id="grid" {bounds} fill="url(#cells)" opacity="0.65"/>\n</svg>\n')
    except BaseException:
        args.output.unlink(missing_ok=True)
        raise


if __name__ == '__main__':
    main()
