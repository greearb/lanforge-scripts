#!/usr/bin/env python3

"""
NAME: lf_create_dut_json.py

PURPOSE:
     This script will create a lf_dut.json file that is used as a input --json_dut to the lf_check.py script
     This script helps to store the of the information on DUT under use
EXAMPLE:
    # For creating dut.json file according to the DUT present:
    lf_create_dut_json.py --file dut.json --dut_name TIP_AP --dut_hw A1.1 --dut_sw 3.0.0.4.3 --dut_model ESP101
    --dut_serial 128765387 --log_level debug --ssid_idx "ssid_idx==0,SSID_USED==OpenWifi-psk21,SSID_PW_USED==OpenWifi,
    BSSID_TO_USE==00:0a:52:7b:37:fe,SECURITY_USED==wpa2"

SCRIPT_CLASSIFICATION:  Creation

SCRIPT_CATEGORIES:   Functional

NOTES:
        This will create a file with the name specified in the CLI  [ --json_dut example_name.json ]
        * Helps to store the data related to the DUT being used

STATUS: BETA RELEASE

VERIFIED_ON:   23-MAY-2023,
             Build Version:  5.4.6
             Kernel Version: 5.19.17+

LICENSE:
          Free to distribute and modify. LANforge systems must be licensed.
          Copyright 2023 Candela Technologies Inc


INCLUDE_IN_README: False


"""

import argparse
import json
import logging
import importlib
import os
import sys

if sys.version_info[0] != 3:
    print("This script requires Python 3")
    exit(1)

# sys.path.append(os.path.join(os.path.abspath(__file__ + "../../../../../")))

logger = logging.getLogger(__name__)
lf_logger_config = importlib.import_module("lf_logger_config")


class lf_create_dut_json():
    def __init__(self,
                 _file,
                 _dut_name,
                 _dut_hw,
                 _dut_sw,
                 _dut_model,
                 _dut_serial,
                 _use_idx_entry_var_dict,
                 _lf_idx_ssid_entry_var_dict,
                 _lf_idx_ssid_pw_entry_var_dict,
                 _lf_idx_bssid_entry_var_dict,
                 _lf_idx_security_entry_var_dict,
                 _dut_upstream_port,
                 _dut_upstream_alias,
                 _dut_database,
                 _mlo_network=None,
                 _guest_networks=None,
                 ):
        self.mlo_network = _mlo_network
        self.guest_networks = _guest_networks
        self.file = _file
        self.dut_name = _dut_name
        self.dut_hw = _dut_hw
        self.dut_sw = _dut_sw
        self.dut_model = _dut_model
        self.dut_serial = _dut_serial
        self.use_idx_entry_var_dict = _use_idx_entry_var_dict
        self.lf_idx_ssid_entry_var_dict = _lf_idx_ssid_entry_var_dict
        self.lf_idx_ssid_pw_entry_var_dict = _lf_idx_ssid_pw_entry_var_dict
        self.lf_idx_bssid_entry_var_dict = _lf_idx_bssid_entry_var_dict
        self.lf_idx_security_entry_var_dict = _lf_idx_security_entry_var_dict

        self.dut_upstream_port = _dut_upstream_port
        self.dut_upstream_alias = _dut_upstream_alias
        self.dut_database = _dut_database

        self.last_idx = 0

    # Return path

    def get_dir(self):
        return os.path.dirname(os.path.abspath(self.file))

    def get_file(self):
        return self.file

    # Helper methods

    def create(self):
        networks = {}
        for idx, enabled in self.use_idx_entry_var_dict.items():
            if enabled.get() == "Use":
                networks[f"ssid_idx={idx}"] = {
                    "ssid_idx": str(idx), "SSID_USED": self.lf_idx_ssid_entry_var_dict[idx].get(),
                    "SSID_PW_USED": self.lf_idx_ssid_pw_entry_var_dict[idx].get(),
                    "BSSID_TO_USE": self.lf_idx_bssid_entry_var_dict[idx].get(),
                    "SECURITY_USED": self.lf_idx_security_entry_var_dict[idx].get(),
                }
        data = {
            os.path.basename(self.file): {"Notes": ["Device under test configuration for lf_check.py"]},
            "test_dut": {
                "DUT_SET_NAME": "DUT_NAME " + self.dut_name, "USE_DUT_NAME": self.dut_name,
                "DUT_HW": self.dut_hw, "DUT_SW": self.dut_sw, "DUT_MODEL": self.dut_model,
                "DUT_SERIAL": self.dut_serial, "UPSTREAM_PORT": self.dut_upstream_port,
                "UPSTREAM_ALIAS": self.dut_upstream_alias, "DATABASE_SQLITE": self.dut_database,
                "wireless_network_dict": networks,
            },
        }

        def add_index(network, default, label):
            try:
                index = int(network.get('ssid_idx', default))
            except (ValueError, TypeError):
                raise ValueError(f'{label}: select an SSID index from 0 through 7.') from None
            if not 0 <= index <= 7:
                raise ValueError(f'{label}: select an SSID index from 0 through 7.')
            network['ssid_idx'] = str(index)
            if network.get('enabled'):
                key = f'ssid_idx={index}'
                if key in networks:
                    raise ValueError(f'{label}: SSID index {index} is already enabled for another network.')
                networks[key] = {key: network.get(key, '') for key in
                                 ('SSID_USED', 'SSID_PW_USED', 'BSSID_TO_USE', 'SECURITY_USED')}
                networks[key]['ssid_idx'] = str(index)

        if self.mlo_network is not None:
            network = dict(self.mlo_network)
            if network.get('enabled'):
                if not network.get('SSID_USED', '').strip():
                    raise ValueError('Enter an SSID for the enabled DUT MLO wireless network.')
                if not network.get('bands') or any(b not in ('2g', '5g', '6g') for b in network['bands']):
                    raise ValueError('Select at least one band for the DUT MLO wireless network.')
            add_index(network, 4, 'MLO network')
            data['test_dut']['mlo_wireless_network'] = network
        if self.guest_networks is not None:
            for band, original_network in self.guest_networks.items():
                network = dict(original_network)
                self.guest_networks[band] = network
                if band not in ('2g', '5g', '6g'):
                    raise ValueError('Unknown guest network band.')
                if network.get('enabled') and not network.get('SSID_USED', '').strip():
                    raise ValueError(f'Enter an SSID for the enabled {band} guest network.')
                add_index(network, {'2g': 5, '5g': 6, '6g': 7}[band], f'{band} guest network')
            data['test_dut']['guest_wireless_network_dict'] = self.guest_networks
        with open(self.file, "w", encoding="utf-8") as output:
            json.dump(data, output, indent=4)

# Feature, Sum up the subtests passed/failed from the kpi files for each run, poke those into the database, and generate a kpi graph for them.


def main():
    parser = argparse.ArgumentParser(
        prog='lf_create_dut_json.py',
        formatter_class=argparse.RawTextHelpFormatter,
        epilog='''\
        lf_create_dut_json.py creates lf_dut.json file for --json_dut input to lf_check.py
        The lf_dut.json file contains dut configuration information
        NOTE: cannot have extra blank lines at the end of the json to work properly

            ''',
        description='''\
NAME: lf_create_dut_json.py

PURPOSE:
     This script will create a lf_dut.json file that is used as a input --json_dut to the lf_check.py script
     This script helps to store the of the information on DUT under use
EXAMPLE:
    # For creating dut.json file according to the DUT present:
    lf_create_dut_json.py --file dut.json --dut_name TIP_AP --dut_hw A1.1 --dut_sw 3.0.0.4.3 --dut_model ESP101
    --dut_serial 128765387 --log_level debug --ssid_idx "ssid_idx==0,SSID_USED==OpenWifi-psk21,SSID_PW_USED==OpenWifi,
    BSSID_TO_USE==00:0a:52:7b:37:fe,SECURITY_USED==wpa2"

SCRIPT_CLASSIFICATION:  Creation

SCRIPT_CATEGORIES:   Functional

NOTES:
        This will create a file with the name specified in the CLI  [ --json example_name.json ]
        * Helps to store the data related to the DUT being used

STATUS: BETA RELEASE

VERIFIED_ON:   23-MAY-2023,
             Build Version:  5.4.6
             Kernel Version: 5.19.17+

LICENSE:
          Free to distribute and modify. LANforge systems must be licensed.
          Copyright 2023 Candela Technologies Inc


INCLUDE_IN_README: False


'''
    )
    parser.add_argument('--file', help='--file lf_dut.json , required', required=True)
    parser.add_argument('--dut_name', help='--dut_name <device under test> required', required=True)
    parser.add_argument('--dut_hw', help='--dut_hw <dut hardware version> ', default='dut_hw')
    parser.add_argument('--dut_sw', help='--dut_sw <dut software version> ', default='dut_sw')
    parser.add_argument('--dut_model', help='--dut_model <dut model> ', default='dut_model')
    parser.add_argument('--dut_serial', help='--dut_serial <dut_serial_num> ', default='123456578')
    parser.add_argument('--dut_upstream_port', help='--dut_upstream_port shelf.resource.<port>  example 1.1.eth3 default eth1', default='1.1.eth2')
    parser.add_argument('--dut_upstream_alias', help='--dut_upstream_alias <port>  example eth3 ', default='eth2')
    parser.add_argument('--dut_database', help='--dut_database <db location>   example ./tools/CT_007_AXE160000_2_5_Gbps_eth1.db default ./tools/DUT_DB', default='./tools/DUT_DB')

    parser.add_argument(
        '--ssid_idx',
        action='append',
        nargs=1,
        required=True,
        help='''
            The ssid_idx is used to enter multiple ssid, ssid password, bssid, security types

        Example:
        --ssid_idx ssid_idx==0,SSID_USED==<ssid>,SSID_PW_USED==<ssid password>,BSSID_TO_USE==<bssid>,SECURITY_USED==<security>'
        --ssid_idx ssid_idx==1,SSID_USED==<ssid>,SSID_PW_USED==<ssid password>,BSSID_TO_USE==<bssid>,SECURITY_USED==<security>'
        --ssid_idx ssid_idx==2,SSID_USED==<ssid>,SSID_PW_USED==<ssid password>,BSSID_TO_USE==<bssid>,SECURITY_USED==<security>'

            The ssid_idx will be used in the test json,  there can be as many combinations of ssid, ssid passwork , bssid and security used
            The bssid is entered as there are usesers that have the same ssid for 24g, 5g, 6g

            NOTE: SSID_USE , SSID_PW_USED , BSSID_TO_USE, SECUITY_USED are keys used by l    m9f_check.py so that test json files may
                    be reused between test setups and only the dut json needs to change.

            '''
    )
    parser.add_argument('--log_level',
                        default=None,
                        help='Set logging level: debug | info | warning | error | critical')

    # logging configuration
    parser.add_argument(
        "--lf_logger_config_json",
        help="--lf_logger_config_json <json file> , json configuration of logger, optional")

    args = parser.parse_args()

    # set up logger
    logger_config = lf_logger_config.lf_logger_config()

    # set the logger level to debug
    if args.log_level:
        logger_config.set_level(level=args.log_level)

    # lf_logger_config_json will take presidence to changing debug levels
    if args.lf_logger_config_json:
        # logger_config.lf_logger_config_json = "lf_logger_config.json"
        logger_config.lf_logger_config_json = args.lf_logger_config_json
        logger_config.load_lf_logger_config()

    _file = args.file
    _dut_name = args.dut_name
    _dut_hw = args.dut_hw
    _dut_sw = args.dut_sw
    _dut_model = args.dut_model
    _dut_serial = args.dut_serial
    _ssid_idx = args.ssid_idx
    _dut_upstream_port = args.dut_upstream_port
    _dut_upstream_alias = args.dut_upstream_alias
    _dut_database = args.dut_database

    dut_json = lf_create_dut_json(_file=_file,
                                  _dut_name=_dut_name,
                                  _dut_hw=_dut_hw,
                                  _dut_sw=_dut_sw,
                                  _dut_model=_dut_model,
                                  _dut_serial=_dut_serial,
                                  _ssid_idx=_ssid_idx,
                                  _dut_upstream_port=_dut_upstream_port,
                                  _dut_upstream_alias=_dut_upstream_alias,
                                  _dut_database=_dut_database)
    dut_json.create()

    logger.info("Device under test json created {file}".format(file=_file))


if __name__ == '__main__':
    main()
