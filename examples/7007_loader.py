#!/usr/bin/env python
"""Load ontology individuals from CSV files into the bundled IEEE 7007 ontologies and save them.

    python examples/7007_loader.py example_data/individuals.csv -o individuals.nt
"""

import argparse
import logging
import sys

from ieee7007 import Evm
from ieee7007.instances_loader import InvalidOntologyCSVFile


def initialize_log(verbosity):
    if verbosity < 1:
        level = 99
    elif verbosity < 2:
        level = logging.INFO
    else:
        level = logging.DEBUG

    logging.basicConfig(level=level, format='[%(asctime)s] %(levelname)s - %(message)s')


def get_cli_arguments():
    parser = argparse.ArgumentParser(
        prog='7007_loader',

        description='''This program loads user-defined ontology individuals from CSV files into
        the IEEE 7007 ontologies (EVM, NEP, TLO) and saves them as N-Triples''',

        epilog='''The 7007 loader was developed by Hugo Constantinopolos.
        hugo.constantinopolos@inf.ufrgs.br''')

    parser.add_argument('individuals_input_files', nargs='+', help='''
    CSV files containing ontology individuals to be loaded.''')
    parser.add_argument('-o', '--output', default='individuals.nt',
                        help='where to save the individuals (default: %(default)s)')
    parser.add_argument('-v', '--verbose', action='count', default=0, help='display logs')
    return parser.parse_args()


def main():
    args = get_cli_arguments()
    initialize_log(args.verbose)

    evm = Evm()
    try:
        evm.load_individuals_from_files(args.individuals_input_files)
    except InvalidOntologyCSVFile as err:
        logging.error(err)
        print(err, file=sys.stderr)
        return -1

    evm.save_to_file(args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
