#!/usr/bin/env python3
"""Launch the Moozic web interface."""

import argparse
from moozic.web import launch


def main():
    parser = argparse.ArgumentParser(description='Launch Moozic web interface')
    parser.add_argument(
        '--share',
        action='store_true',
        help='Create a public share link'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=7860,
        help='Server port (default: 7860)'
    )

    args = parser.parse_args()
    launch(share=args.share, server_port=args.port)


if __name__ == '__main__':
    main()
