#!/usr/bin/env python3

import tkinter
from tkinter import ttk, messagebox
from lf_json_viewer import view_json
import importlib
from lf_output_directory import ensure_output_directories
import os

lf_dut_json = importlib.import_module("lf_create_dut_json")


class lf_create_dut_tab():
    def __init__(self, dut_tab, window_tooltip, current_working_directory):
        self.dut_tab = dut_tab
        self.window_tooltip = window_tooltip
        self.current_working_directory = current_working_directory

        # -----------------------------------------------------------------------------------
        #
        #  Create DUT json
        #
        # ------------------------------------------------------------------------------------

        self.lf_dut_tab_frame = tkinter.Frame(self.dut_tab)
        self.lf_dut_tab_frame.pack()

        # lanforge Information for json
        self.lf_dut_frame = tkinter.LabelFrame(self.lf_dut_tab_frame, text="Device Unter Test (DUT) Information")
        self.lf_dut_frame.grid(row=0, column=0, sticky="news", padx=5, pady=5)

        self.lf_dut_name = tkinter.Label(self.lf_dut_frame, text="DUT Name")
        self.lf_dut_name.grid(row=1, column=0)
        self.lf_dut_name_entry_var = tkinter.StringVar()
        self.lf_dut_name_entry_var.set("dut_name")
        self.lf_dut_name_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_name_entry_var)
        self.lf_dut_name_entry.grid(row=1, column=1)
        self.window_tooltip.bind(self.lf_dut_name_entry, 'Enter DUT Name with no spaces')

        self.lf_dut_hw_ver = tkinter.Label(self.lf_dut_frame, text='HW Version')
        self.lf_dut_hw_ver.grid(row=1, column=2)
        self.lf_dut_hw_ver_entry_var = tkinter.StringVar()
        self.lf_dut_hw_ver_entry_var.set("hw_ver_1.1")
        self.lf_dut_hw_ver_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_hw_ver_entry_var)
        self.lf_dut_hw_ver_entry.grid(row=1, column=3)
        self.window_tooltip.bind(self.lf_dut_hw_ver_entry, 'Enter DUT Hardware Version')

        self.lf_dut_sw_ver = tkinter.Label(self.lf_dut_frame, text="SW Version")
        self.lf_dut_sw_ver.grid(row=1, column=4)
        self.lf_dut_sw_ver_entry_var = tkinter.StringVar()
        self.lf_dut_sw_ver_entry_var.set("sw_ver_1.1")
        self.lf_dut_sw_ver_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_sw_ver_entry_var)
        self.lf_dut_sw_ver_entry.grid(row=1, column=5)
        self.window_tooltip.bind(self.lf_dut_sw_ver_entry, 'Enter DUT Software Version')

        # second row
        self.lf_dut_model = tkinter.Label(self.lf_dut_frame, text='Model')
        self.lf_dut_model.grid(row=2, column=0)
        self.lf_dut_model_entry_var = tkinter.StringVar()
        self.lf_dut_model_entry_var.set("dut_model")
        self.lf_dut_model_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_model_entry_var)
        self.lf_dut_model_entry.grid(row=2, column=1)
        self.window_tooltip.bind(self.lf_dut_model_entry, 'Enter DUT Model')

        self.lf_dut_serial_rig = tkinter.Label(self.lf_dut_frame, text="Serial Number")
        self.lf_dut_serial_rig.grid(row=2, column=2)
        self.lf_dut_serial_entry_var = tkinter.StringVar()
        self.lf_dut_serial_entry_var.set("serial_1.1")
        self.lf_dut_serial_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_serial_entry_var)
        self.lf_dut_serial_entry.grid(row=2, column=3)
        self.window_tooltip.bind(self.lf_dut_serial_entry, 'Enter DUT serial number')

        self.lf_dut_upstream_port = tkinter.Label(self.lf_dut_frame, text='Upstream Port')
        self.lf_dut_upstream_port.grid(row=2, column=4)
        self.lf_dut_upstream_port_entry_var = tkinter.StringVar()
        self.lf_dut_upstream_port_entry_var.set("1.1.eth2")
        self.lf_dut_upstream_port_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_upstream_port_entry_var)
        self.lf_dut_upstream_port_entry.grid(row=2, column=5)
        self.window_tooltip.bind(self.lf_dut_upstream_port_entry, 'Enter DUT upstream port example: 1.1.eth2')

        # third row
        self.lf_dut_upstream_alias = tkinter.Label(self.lf_dut_frame, text="Upstream Alias")
        self.lf_dut_upstream_alias.grid(row=3, column=0)
        self.lf_dut_upstream_alias_entry_var = tkinter.StringVar()
        self.lf_dut_upstream_alias_entry_var.set("eth2")
        self.lf_dut_upstream_alias_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_upstream_alias_entry_var)
        self.lf_dut_upstream_alias_entry.grid(row=3, column=1)
        self.window_tooltip.bind(self.lf_dut_upstream_alias_entry, 'Enter dut upstream port alias example: eth2')

        self.lf_dut_db = tkinter.Label(self.lf_dut_frame, text="DUT Database")
        self.lf_dut_db.grid(row=3, column=2)
        self.lf_dut_db_entry_var = tkinter.StringVar()
        self.lf_dut_db_entry_var.set("DUT_DB")
        self.lf_dut_db_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_db_entry_var)
        self.lf_dut_db_entry.grid(row=3, column=3)
        self.window_tooltip.bind(self.lf_dut_db_entry, 'Enter SQLite Database for DUT this superseeds DB entered for LANforge Rig information')

        self.lf_dut_file = tkinter.Label(self.lf_dut_frame, text='json file')
        self.lf_dut_file.grid(row=4, column=0)
        self.lf_dut_file_entry_var = tkinter.StringVar()
        self.lf_dut_file_entry_var.set("ct_dut.json")
        self.lf_dut_file_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_file_entry_var)
        self.lf_dut_file_entry.grid(row=4, column=1, columnspan=2, sticky="ew")
        dut_file_tool_tip_text = "Save DUT JSON in 'json directory', or if blank use the current working directory: {}".format(self.current_working_directory)
        self.window_tooltip.bind(self.lf_dut_file_entry, dut_file_tool_tip_text)

        self.lf_dut_dir = tkinter.Label(self.lf_dut_frame, text='json directory')
        self.lf_dut_dir.grid(row=4, column=3)
        self.lf_dut_dir_entry_var = tkinter.StringVar(value="")
        self.lf_dut_dir_entry = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_dut_dir_entry_var)
        self.lf_dut_dir_entry.grid(row=4, column=4, columnspan=2, sticky="ew")
        self.window_tooltip.bind(self.lf_dut_dir_entry,
                                 'Directory for DUT JSON; leave blank to use the current working directory')

        # forth row
        self.use_idx_entry_var_dict = {}
        self.use_idx_var_dict = {}
        self.use_idx_check_dict = {}

        self.lf_idx_ssid_dict = {}
        self.lf_idx_ssid_entry_var_dict = {}
        self.lf_idx_ssid_entry_dict = {}

        self.lf_idx_ssid_pw_dict = {}
        self.lf_idx_ssid_pw_entry_var_dict = {}
        self.lf_idx_ssid_pw_entry_dict = {}

        self.lf_idx_bssid_dict = {}
        self.lf_idx_bssid_entry_var_dict = {}
        self.lf_idx_bssid_entry_dict = {}

        self.lf_idx_security_dict = {}
        self.lf_idx_security_entry_var_dict = {}
        self.lf_idx_security_entry_dict = {}

        self.lf_radio_label_dict = {}

        self.lf_idx_type_dict = {}
        self.lf_idx_type_list = ["", "2g", "5g", "6g"]

        # Dut Information
        dut_row = 6

        self.lf_idx_ssid = tkinter.Label(self.lf_dut_frame, text='SSID')
        self.lf_idx_ssid.grid(row=dut_row, column=1)

        self.lf_idx_ssid_pw = tkinter.Label(self.lf_dut_frame, text='SSID Password')
        self.lf_idx_ssid_pw.grid(row=dut_row, column=2)

        self.lf_idx_bssid = tkinter.Label(self.lf_dut_frame, text='BSSID')
        self.lf_idx_bssid.grid(row=dut_row, column=3)

        self.lf_idx_security = tkinter.Label(self.lf_dut_frame, text='security')
        self.lf_idx_security.grid(row=dut_row, column=4)

        # self.lf_idx_mode = tkinter.Label(self.lf_dut_frame, text='mode')
        # self.lf_idx_mode.grid(row=dut_row, column= 5)

        self.lf_dut_last_row = 0

        # TODO have ability to create multiple strings
        self.lf_idx_upper_range = 4
        for idx in range(0, self.lf_idx_upper_range):

            self.use_idx_entry_var_dict[idx] = tkinter.StringVar(value="Use")
            # self.use_idx_entry_var_dict[idx].set("Use")
            self.use_idx_var_dict[idx] = self.use_idx_entry_var_dict[idx]
            use_idx_check = tkinter.Checkbutton(self.lf_dut_frame, text="Use Index", variable=self.use_idx_entry_var_dict[idx],
                                                onvalue="Use", offvalue="Do Not Use")
            use_idx_check.grid(row=idx + dut_row + 1, column=0)

            self.lf_idx_ssid_entry_var_dict[idx] = tkinter.StringVar()
            self.lf_idx_ssid_entry_var_dict[idx].set("ssid")
            self.lf_idx_ssid_entry_dict[idx] = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_idx_ssid_entry_var_dict[idx])
            self.lf_idx_ssid_entry_dict[idx].grid(row=idx + dut_row + 1, column=1)
            self.window_tooltip.bind(self.lf_idx_ssid_entry_dict[idx], 'Enter SSID')

            self.lf_idx_ssid_pw_entry_var_dict[idx] = tkinter.StringVar()
            self.lf_idx_ssid_pw_entry_var_dict[idx].set("ssid_pw")
            self.lf_idx_ssid_pw_entry_dict[idx] = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_idx_ssid_pw_entry_var_dict[idx])
            self.lf_idx_ssid_pw_entry_dict[idx].grid(row=idx + dut_row + 1, column=2)
            self.window_tooltip.bind(self.lf_idx_ssid_pw_entry_dict[idx], 'Enter SSID Password')

            self.lf_idx_bssid_entry_var_dict[idx] = tkinter.StringVar()
            self.lf_idx_bssid_entry_var_dict[idx].set("00:00:00:00:00:00")
            self.lf_idx_bssid_entry_dict[idx] = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_idx_bssid_entry_var_dict[idx])
            self.lf_idx_bssid_entry_dict[idx].grid(row=idx + dut_row + 1, column=3)
            self.window_tooltip.bind(self.lf_idx_bssid_entry_dict[idx], 'Enter BSSID')

            self.lf_idx_security_entry_var_dict[idx] = tkinter.StringVar()
            self.lf_idx_security_entry_var_dict[idx].set("wpa2")
            self.lf_idx_security_entry_dict[idx] = tkinter.Entry(self.lf_dut_frame, textvariable=self.lf_idx_security_entry_var_dict[idx])
            self.lf_idx_security_entry_dict[idx].grid(row=idx + dut_row + 1, column=4)
            self.window_tooltip.bind(self.lf_idx_security_entry_dict[idx], 'Enter security example: wpa2')

            radio_text = "Radio-{num}".format(num=idx + 1)
            self.lf_radio_label_dict[idx] = tkinter.Label(self.lf_dut_frame, text=radio_text)
            self.lf_radio_label_dict[idx].grid(row=idx + dut_row + 1, column=5)

            self.lf_dut_last_row = idx + dut_row + 1

        self.lf_radio_2g = tkinter.Label(self.lf_dut_frame, text='Radio 2g')
        self.lf_radio_2g.grid(row=self.lf_dut_last_row + 1, column=0)
        self.lf_radio_2g_combobox = ttk.Combobox(self.lf_dut_frame, values=["<Custom>", "Radio-1", "Radio-2", "Radio-3", "Radio-4", "Radio-5", "Radio-6", "Radio-7", "Radio-8"])
        self.lf_radio_2g_combobox.current(1)
        self.lf_radio_2g_combobox.grid(row=self.lf_dut_last_row + 1, column=1)
        self.window_tooltip.bind(self.lf_radio_2g_combobox, '''Select the Radio to be used by 2g
                           Radio-N uses SSID index N-1. Defaults: MLO index 4 = Radio-5; guests indexes 5/6/7 = Radios 6/7/8.''')

        self.lf_radio_5g = tkinter.Label(self.lf_dut_frame, text='Radio 5g')
        self.lf_radio_5g.grid(row=self.lf_dut_last_row + 1, column=2)
        self.lf_radio_5g_combobox = ttk.Combobox(self.lf_dut_frame, values=["<Custom>", "Radio-1", "Radio-2", "Radio-3", "Radio-4", "Radio-5", "Radio-6", "Radio-7", "Radio-8"])
        self.lf_radio_5g_combobox.current(2)
        self.lf_radio_5g_combobox.grid(row=self.lf_dut_last_row + 1, column=3)
        self.window_tooltip.bind(self.lf_radio_5g_combobox, '''Select the Radio to be used by 5g
                           Radio-N uses SSID index N-1. Defaults: MLO index 4 = Radio-5; guests indexes 5/6/7 = Radios 6/7/8.''')

        self.lf_radio_6g = tkinter.Label(self.lf_dut_frame, text='Radio 6g')
        self.lf_radio_6g.grid(row=self.lf_dut_last_row + 1, column=4)
        self.lf_radio_6g_combobox = ttk.Combobox(self.lf_dut_frame, values=["<Custom>", "Radio-1", "Radio-2", "Radio-3", "Radio-4", "Radio-5", "Radio-6", "Radio-7", "Radio-8"])
        self.lf_radio_6g_combobox.current(3)
        self.lf_radio_6g_combobox.grid(row=self.lf_dut_last_row + 1, column=5)
        self.window_tooltip.bind(self.lf_radio_6g_combobox, '''Select the Radio to be used by 6g
                           Radio-N uses SSID index N-1. Defaults: MLO index 4 = Radio-5; guests indexes 5/6/7 = Radios 6/7/8.''')

        self.lf_dut_save = ttk.Button(self.lf_dut_frame, text='Create DUT Json', command=self.create_dut_json)
        self.lf_dut_save.grid(row=self.lf_dut_last_row + 2, column=0, sticky="news", padx=20, pady=10)
        dut_tool_tip_text = "Save DUT JSON in 'json directory', or if blank use the current working directory: {}".format(self.current_working_directory)
        self.window_tooltip.bind(self.lf_dut_save, dut_tool_tip_text)

        self.lf_dut_view = ttk.Button(self.lf_dut_frame, text='View DUT JSON', command=self.view_dut_json)
        self.lf_dut_view.grid(row=self.lf_dut_last_row + 2, column=1, sticky="news", padx=20, pady=10)
        self.window_tooltip.bind(self.lf_dut_view, 'View the existing file selected by JSON file and JSON directory')

        self.create_extra_network_sections()

        # Max Stations
        for widget in self.lf_dut_frame.winfo_children():
            widget.grid_configure(padx=5, pady=5)

        # -----------------------------------------------------------------------------------
        #
        #  END Create DUT json
        #
        # ------------------------------------------------------------------------------------

    def create_extra_network_sections(self):
        self.mlo_network_vars = self.create_network_editor(
            "DUT MLO wireless network", 1, mlo=True)
        self.guest_network_vars = self.create_network_editor(
            "DUT Guest wireless network", 2, mlo=False)

    def create_network_editor(self, title, row, mlo):
        frame = tkinter.LabelFrame(self.lf_dut_tab_frame, text=title)
        frame.grid(row=row, column=0, sticky="news", padx=5, pady=5)
        tkinter.Label(frame, text="MLO Network" if mlo else "Band").grid(row=0, column=0)
        headers = ("Enable", "SSID", "Password", "BSSID", "Security", "Hide SSID")
        for column, text in enumerate(headers, 1):
            tkinter.Label(frame, text=text).grid(row=0, column=column)
        tkinter.Label(frame, text="SSID Index").grid(row=0, column=8)
        networks = {}
        for r, band in enumerate(("mlo",) if mlo else ("2g", "5g", "6g"), 1):
            variables = {'enabled': tkinter.BooleanVar(value=False),
                         'hidden': tkinter.BooleanVar(value=False)}
            tkinter.Label(frame, text="MLO" if mlo else band).grid(row=r, column=0)
            for key, column in (('enabled', 1), ('hidden', 7)):
                widget = tkinter.Checkbutton(frame, variable=variables[key])
                widget.grid(row=r, column=column)
                self.window_tooltip.bind(widget, "Enable this network in DUT JSON." if key == 'enabled' else "Record that the DUT hides this SSID.")
            for column, (key, label) in enumerate((('SSID_USED', 'SSID'), ('SSID_PW_USED', 'Password'),
                                                  ('BSSID_TO_USE', 'BSSID'), ('SECURITY_USED', 'Security')), 2):
                variables[key] = tkinter.StringVar(value='wpa3' if key == 'SECURITY_USED' and mlo else 'wpa2' if key == 'SECURITY_USED' else '')
                if key == 'SECURITY_USED':
                    widget = ttk.Combobox(frame, textvariable=variables[key], values=['open', 'wpa2', 'wpa3', 'wpa3-transition'], width=16)
                else:
                    widget = tkinter.Entry(frame, textvariable=variables[key], width=18)
                widget.grid(row=r, column=column)
                self.window_tooltip.bind(widget, f"{label} for this {'MLO' if mlo else 'guest'} network. Enabled networks are exported at their selected SSID index for test lookup.")
            default_index = 4 if mlo else {'2g': 5, '5g': 6, '6g': 7}[band]
            variables['ssid_idx'] = tkinter.StringVar(value=str(default_index))
            selector = ttk.Combobox(frame, textvariable=variables['ssid_idx'], values=list(range(8)), width=5, state='readonly')
            selector.grid(row=r, column=8)
            self.window_tooltip.bind(selector, "SSID index referenced by test JSON. Index N maps to DUT Radio-(N+1). Use a unique index for each enabled network.")
            networks[band] = variables
        if mlo:
            variables['bands'] = {}
            for column, band in enumerate(('2g', '5g', '6g'), 1):
                variables['bands'][band] = tkinter.BooleanVar(value=True)
                widget = tkinter.Checkbutton(frame, text=band, variable=variables['bands'][band])
                widget.grid(row=2, column=column)
                self.window_tooltip.bind(widget, f"Include {band} in the DUT MLO wireless network.")
            return variables
        return networks

    def get_network_indexes(self, radio_frame=None):
        indexes = [i for i, enabled in self.use_idx_entry_var_dict.items() if enabled.get() == 'Use']
        networks = [self.mlo_network_vars] + list(self.guest_network_vars.values())
        for network in networks:
            if not network['enabled'].get():
                continue
            index = int(network['ssid_idx'].get())
            if not 0 <= index <= 7 or index in indexes:
                raise ValueError(f'SSID index {index} is already enabled or outside 0 through 7.')
            indexes.append(index)
        if not indexes:
            raise ValueError('Enable at least one DUT wireless network.')
        if radio_frame is not None:
            for band in ('2g', '5g', '6g'):
                selections = getattr(radio_frame, f'use_radio_{band}_var_dict')
                active = any(radio_frame.use_radio_var_dict[i].get() == 'Use' and selected.get() == 'Use'
                             for i, selected in selections.items())
                if active:
                    value = getattr(self, f'lf_radio_{band}_combobox').get()
                    if value not in [f'Radio-{index + 1}' for index in indexes]:
                        raise ValueError(f'{band}: select a DUT radio whose SSID index is enabled (Radio-N uses index N-1).')
        return sorted(indexes)

    @staticmethod
    def network_settings(variables):
        return {key: [band for band, selected in value.items() if selected.get()]
                if key == 'bands' else value.get() for key, value in variables.items()}

    def dut_json_path(self):
        filename = self.lf_dut_file_entry_var.get().strip()
        if not filename:
            raise ValueError("Enter a DUT JSON filename.")
        directory = self.lf_dut_dir_entry_var.get().strip()
        return os.path.join(directory, filename) if directory else filename

    def view_dut_json(self):
        view_json(self.dut_tab, self.lf_dut_file_entry_var.get(),
                  self.lf_dut_dir_entry_var.get(), title="DUT JSON")

    def create_dut_json(self):
        try:
            output_path = self.dut_json_path()
        except ValueError as error:
            messagebox.showerror(title="Invalid DUT JSON path", message=str(error))
            return

        for idx in range(0, self.lf_idx_upper_range):

            self.use_idx_entry_var_dict[idx].get()
            self.lf_idx_ssid_entry_var_dict[idx].get()
            self.lf_idx_ssid_pw_entry_var_dict[idx].get()
            self.lf_idx_bssid_entry_var_dict[idx].get()
            self.lf_idx_security_entry_var_dict[idx].get()

        dut_json = lf_dut_json.lf_create_dut_json(
            _file=output_path,
            _dut_name=self.lf_dut_name_entry_var.get(),
            _dut_hw=self.lf_dut_hw_ver_entry_var.get(),
            _dut_sw=self.lf_dut_sw_ver_entry_var.get(),
            _dut_model=self.lf_dut_model_entry_var.get(),
            _dut_serial=self.lf_dut_serial_entry_var.get(),
            _use_idx_entry_var_dict=self.use_idx_entry_var_dict,
            _lf_idx_ssid_entry_var_dict=self.lf_idx_ssid_entry_var_dict,
            _lf_idx_ssid_pw_entry_var_dict=self.lf_idx_ssid_pw_entry_var_dict,
            _lf_idx_bssid_entry_var_dict=self.lf_idx_bssid_entry_var_dict,
            _lf_idx_security_entry_var_dict=self.lf_idx_security_entry_var_dict,
            _dut_upstream_port=self.lf_dut_upstream_port_entry_var.get(),
            _dut_upstream_alias=self.lf_dut_upstream_alias_entry_var.get(),
            _mlo_network=self.network_settings(self.mlo_network_vars),
            _guest_networks={band: self.network_settings(values) for band, values in self.guest_network_vars.items()},
            _dut_database=self.lf_dut_db_entry_var.get()
        )

        if not ensure_output_directories([output_path], parent=self.dut_tab):
            return
        try:
            dut_json.create()
        except (ValueError, OSError) as error:
            messagebox.showerror(title="Cannot Create DUT JSON", message=str(error))
            return
        self.lf_dut_dir_entry_var.set(dut_json.get_dir())
        self.lf_dut_file_entry_var.set(os.path.basename(dut_json.get_file()))
        messagebox.showinfo(title="success", message=os.path.abspath(dut_json.get_file()) + " created")
