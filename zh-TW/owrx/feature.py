import subprocess
from functools import reduce
from operator import and_
import re
from distutils.version import LooseVersion, StrictVersion
import inspect
from owrx.config.core import CoreConfig
from owrx.config import Config
import shlex
import os
from datetime import datetime, timedelta

import logging

logger = logging.getLogger(__name__)


class UnknownFeatureException(Exception):
    pass


class FeatureCache(object):
    sharedInstance = None

    @staticmethod
    def getSharedInstance():
        if FeatureCache.sharedInstance is None:
            FeatureCache.sharedInstance = FeatureCache()
        return FeatureCache.sharedInstance

    def __init__(self):
        self.cache = {}
        self.cachetime = timedelta(hours=2)

    def has(self, feature):
        if feature not in self.cache:
            return False
        now = datetime.now()
        if self.cache[feature]["valid_to"] < now:
            return False
        return True

    def get(self, feature):
        return self.cache[feature]["value"]

    def set(self, feature, value):
        valid_to = datetime.now() + self.cachetime
        self.cache[feature] = {"value": value, "valid_to": valid_to}


class FeatureDetector(object):
    features = {
        # core features; we won't start without these
        "core": ["csdr"],
        # different types of sdrs and their requirements
        "rtl_sdr": ["rtl_connector"],
        "rtl_sdr_soapy": ["soapy_connector", "soapy_rtl_sdr"],
        "rtl_tcp": ["rtl_tcp_connector"],
        "sdrplay": ["soapy_connector", "soapy_sdrplay"],
        "sxceiver": ["soapy_connector", "soapy_sx"],
        "elad": ["soapy_connector", "soapy_elad"],
        "mirics": ["soapy_connector", "soapy_mirics"],
        "malahit_rr": ["soapy_connector", "soapy_malahit_rr"],
        "hackrf": ["soapy_connector", "soapy_hackrf"],
        "perseussdr": ["perseustest", "nmux"],
        "airspy": ["soapy_connector", "soapy_airspy"],
        "airspyhf": ["soapy_connector", "soapy_airspyhf"],
        "hydrasdr": ["soapy_connector", "soapy_hydrasdr"],
        "afedri": ["soapy_connector", "soapy_afedri"],
        "lime_sdr": ["soapy_connector", "soapy_lime_sdr"],
        "fifi_sdr": ["alsa", "rockprog", "nmux"],
        "pluto_sdr": ["soapy_connector", "soapy_pluto_sdr"],
        "soapy_remote": ["soapy_connector", "soapy_remote"],
        "uhd": ["soapy_connector", "soapy_uhd"],
        "radioberry": ["soapy_connector", "soapy_radioberry"],
        "fcdpp": ["soapy_connector", "soapy_fcdpp"],
        "bladerf": ["soapy_connector", "soapy_bladerf"],
        "iqfile": ["soapy_connector", "soapy_iqfile"],
        "sddc": ["sddc_connector"],
        "sddc_soapy": ["soapy_connector", "soapy_sddc"],
        "hpsdr": ["hpsdr_connector"],
        "runds": ["runds_connector"],
        # optional features and their requirements
        "digital_voice_digiham": ["digiham", "codecserver_ambe"],
        "digital_voice_freedv": ["freedv_rx"],
        "digital_voice_rade": ["webrx_rade_decode"],
        "digital_voice_m17": ["m17_demod"],
        "wsjt-x": ["wsjtx"],
        "wsjt-x-2-3": ["wsjtx_2_3"],
        "wsjt-x-2-4": ["wsjtx_2_4"],
        "msk144": ["msk144decoder"],
        "packet": ["direwolf", "aprs_symbols"],
        "pocsag": ["digiham"],
        "js8call": ["js8", "js8py"],
        "drm": ["dream"],
        "dream-2-2": ["dream_2_2"],
        "adsb": ["dump1090"],
        "uat": ["dump978"],
        "ism": ["rtl_433"],
        "hfdl": ["dumphfdl"],
        "vdl2": ["dumpvdl2"],
        "acars": ["acarsdec"],
        "tetra": ["tetrarx"],
        "page": ["multimon"],
        "selcall": ["multimon"],
        "eas": ["multimon"],
        "wxsat": ["satdump"],
        "png": ["imagemagick"],
        "rds": ["redsea"],
        "dab": ["csdreti", "dablin"],
        "mqtt": ["paho_mqtt"],
        "hdradio": ["nrsc5"],
        "rigcontrol": ["hamlib"],
        "skimmer": ["csdr_skimmer"],
        "sonde": ["sonde_rs"],
        "mp3": ["lame"],
        "lora": ["lorarx"],
        "meshtastic": ["lorarx", "py_meshtastic"],
        "speech": ["whisper"],
    }

    def feature_availability(self):
        return {name: self.is_available(name) for name in FeatureDetector.features}

    def feature_report(self):
        def requirement_details(name):
            available = self.has_requirement(name)
            return {
                "available": available,
                # as of now, features are always enabled as soon as they are available. this may change in the future.
                "enabled": available,
                "description": self.get_requirement_description(name),
            }

        def feature_details(name):
            return {
                "available": self.is_available(name),
                "requirements": {name: requirement_details(name) for name in self.get_requirements(name)},
            }

        return {name: feature_details(name) for name in FeatureDetector.features}

    def is_available(self, feature):
        return self.has_requirements(self.get_requirements(feature))

    def get_failed_requirements(self, feature):
        return [req for req in self.get_requirements(feature) if not self.has_requirement(req)]

    def get_requirements(self, feature):
        try:
            return FeatureDetector.features[feature]
        except KeyError:
            raise UnknownFeatureException('Feature "{0}" is not known.'.format(feature))

    def has_requirements(self, requirements):
        passed = True
        for requirement in requirements:
            passed = passed and self.has_requirement(requirement)
        return passed

    def _get_requirement_method(self, requirement):
        methodname = "has_" + requirement
        if hasattr(self, methodname) and callable(getattr(self, methodname)):
            return getattr(self, methodname)
        return None

    def has_requirement(self, requirement):
        cache = FeatureCache.getSharedInstance()
        if cache.has(requirement):
            return cache.get(requirement)

        method = self._get_requirement_method(requirement)
        result = False
        if method is not None:
            result = method()
        else:
            logger.error("detection of requirement {0} not implement. please fix in code!".format(requirement))

        cache.set(requirement, result)
        return result

    def get_requirement_description(self, requirement):
        return inspect.getdoc(self._get_requirement_method(requirement))

    def command_is_runnable(self, command, expected_result=None):
        tmp_dir = CoreConfig().get_temporary_directory()
        cmd = shlex.split(command)
        env = os.environ.copy()
        # prevent X11 programs from opening windows if called from a GUI shell
        env.pop("DISPLAY", None)
        try:
            process = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=tmp_dir,
                env=env,
            )
            while True:
                try:
                    rc = process.wait(10)
                    break
                except subprocess.TimeoutExpired:
                    logger.warning("feature check command \"%s\" did not return after 10 seconds!", command)
                    process.kill()

            if expected_result is None:
                return rc != 32512
            else:
                return rc == expected_result
        except (FileNotFoundError, PermissionError):
            return False

    def has_csdr(self):
        """
        OpenWebRX 使用 [CSDR](https://github.com/jketterl/csdr) 項目提供的解調器和流水線工具。此外還必須安裝 [PyCSDR](https://github.com/jketterl/pycsdr)，以提供 CSDR 的 Python 綁定。OpenWebRX 軟體源中的 `python3-csdr` 軟體包應該就是您所需的全部。安裝此軟體包後別忘了重啟 OpenWebRX。
        """
        required_version = LooseVersion("0.18.0")

        try:
            from pycsdr.modules import csdr_version
            from pycsdr.modules import version as pycsdr_version

            return (
                LooseVersion(csdr_version) >= required_version and
                LooseVersion(pycsdr_version) >= required_version
            )
        except ImportError:
            return False

    def has_nmux(self):
        """
        Nmux 是 [CSDR](https://github.com/jketterl/csdr) 項目提供的工具，用於 IQ 數據流的內部分路復用。您可以從 OpenWebRX 軟體源安裝 `nmux` 軟體包。
        """
        return self.command_is_runnable("nmux --help")

    def has_perseustest(self):
        """
        要使用 Microtelecom Perseus HF 接收機，請[下載](https://github.com/Microtelecom/libperseus-sdr/releases/download/v0.8.2/libperseus_sdr-0.8.2.tar.gz)、編譯並安裝 `libperseus-sdr` 庫和工具：
        ```
         sudo apt install libusb-1.0-0-dev
         tar -zxvf libperseus_sdr-0.8.2.tar.gz
         cd libperseus_sdr-0.8.2/
         ./configure
         make
         sudo make install
         sudo ldconfig
         perseustest
        ```
        """
        return self.command_is_runnable("perseustest -h")

    def has_digiham(self):
        """
        OpenWebRX 使用 [DigiHAM](https://github.com/jketterl/digiham) 庫處理數字語音模式。此外還必須安裝 [PyDigiHAM](https://github.com/jketterl/pydigiham)，以提供 DigiHAM 的 Python 綁定。OpenWebRX 軟體源中的 `python3-digiham` 軟體包應該就是您所需的全部。安裝此軟體包後別忘了重啟 OpenWebRX。
        """
        required_version = LooseVersion("0.6")

        try:
            from digiham.modules import digiham_version as digiham_version
            from digiham.modules import version as pydigiham_version

            return (
                LooseVersion(digiham_version) >= required_version
                and LooseVersion(pydigiham_version) >= required_version
            )
        except ImportError:
            return False

    def _check_connector(self, command, required_version):
        owrx_connector_version_regex = re.compile("^{} version (.*)$".format(re.escape(command)))

        try:
            process = subprocess.Popen([command, "--version"], stdout=subprocess.PIPE)
            matches = owrx_connector_version_regex.match(process.stdout.readline().decode())
            if matches is None:
                return False
            version = LooseVersion(matches.group(1))
            process.wait(1)
            return version >= required_version
        except (FileNotFoundError, PermissionError):
            return False

    def _check_owrx_connector(self, command):
        return self._check_connector(command, LooseVersion("0.5"))

    def has_rtl_connector(self):
        """
        [OWRX Connector](https://github.com/jketterl/owrx_connector) 提供 RTL-SDR 硬體與 OpenWebRX 之間的直接接口。您可以從 OpenWebRX 軟體源安裝 `owrx-connector` 軟體包。
        """
        return self._check_owrx_connector("rtl_connector")

    def has_rtl_tcp_connector(self):
        """
        [OWRX Connector](https://github.com/jketterl/owrx_connector) 提供聯網的 RTL-SDR 硬體與 OpenWebRX 之間的直接接口。您可以從 OpenWebRX 軟體源安裝 `owrx-connector` 軟體包。
        """
        return self._check_owrx_connector("rtl_tcp_connector")

    def has_soapy_connector(self):
        """
        [OWRX Connector](https://github.com/jketterl/owrx_connector) 提供 Soapy SDR API 與 OpenWebRX 之間的直接接口。您可以從 OpenWebRX 軟體源安裝 `owrx-connector` 軟體包。
        """
        return self._check_owrx_connector("soapy_connector")

    def _has_soapy_driver(self, driver):
        try:
            process = subprocess.Popen(["soapy_connector", "--listdrivers"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

            drivers = [line.decode().strip() for line in process.stdout]
            process.wait(1)

            return driver in drivers
        except (FileNotFoundError, PermissionError):
            return False

    def has_soapy_rtl_sdr(self):
        """
        [用於 RTL-SDR 設備的 SoapySDR 模塊](https://github.com/pothosware/SoapyRTLSDR/wiki)可作為 rtl_connector 的替代方案。它還提供對直接採樣模式的支持。大多數 Linux 發行版都提供 `soapysdr-module-rtlsdr` 軟體包。
        """
        return self._has_soapy_driver("rtlsdr")

    def has_soapy_sdrplay(self):
        """
        [用於 SDRPlay 設備的 SoapySDR 模塊](https://github.com/SDRplay/SoapySDRPlay)是與 SDRPlay 設備（RSP1*、RSP2*、RSPdx、RSPduo 等）連接所必需的。您可以從 OpenWebRX+ 軟體源安裝 `soapysdr-module-sdrplay3` 軟體包。您還需要從製造商處手動安裝最新版 [SDRPlay APIv3 庫](https://www.sdrplay.com/api/)。
        """
        return self._has_soapy_driver("sdrplay")

    def has_soapy_sx(self):
        """
        [用於 SXceiver 的 SoapySX 模塊](https://github.com/tejeez/sxxcvr)是與 OH2EAT 官方 SXceiver 以及其他基於 SX1255 IQ 收發信機 IC 的 Raspberry Pi HAT（也可能包括其他板卡）連接所必需的。您可以從給定的源碼編譯它們，同時還需要 Raspberry Pi 所需的 DTOverlay 模塊。
        """
        return self._has_soapy_driver("sx")

    def has_soapy_elad(self):
        """
        [用於 ELAD 設備的 SoapySDR 模塊](https://github.com/DisagioDigitale/SoapyELAD)是與 ELAD FDM-S2 硬體連接所必需的。
        """
        return self._has_soapy_driver("elad")

    def has_soapy_mirics(self):
        """
        [用於 Mirics 設備的 SoapySDR 模塊](https://github.com/ericek111/SoapyMiri)是與基於 Mirics 的硬體（MSi001 + MSi2500）連接所必需的。您還需要安裝 [libmirisdr-5](https://github.com/ericek111/libmirisdr-5) 庫。
        """
        return self._has_soapy_driver("soapyMiri")

    def has_soapy_malahit_rr(self):
        """
        [用於 Malahit Remote Radio 的 SoapySDR 模塊](https://github.com/luarvique/SoapyMalahitR1)是與 Malahit-R1 設備連接所必需的。您可以從 OpenWebRX+ 軟體源安裝 `soapysdr-module-malahit-rr` 軟體包。
        """
        return self._has_soapy_driver("malahitrr")

    def has_soapy_airspy(self):
        """
        [用於 Airspy 設備的 SoapySDR 模塊](https://github.com/pothosware/SoapyAirspy/wiki)是與 Airspy 設備（Airspy R2、Airspy Mini 等）連接所必需的。大多數 Linux 發行版都提供 `soapysdr-module-airspy` 軟體包。
        """
        return self._has_soapy_driver("airspy")

    def has_soapy_airspyhf(self):
        """
        [用於 AirspyHF 設備的 SoapySDR 模塊](https://github.com/pothosware/SoapyAirspyHF/wiki)是與 Airspy HF 設備（Airspy HF+、Airspy HF Discovery 等）連接所必需的。
        """
        return self._has_soapy_driver("airspyhf")

    def has_soapy_hydrasdr(self):
        """
        [用於 RFOne 設備的 SoapySDR 模塊](https://github.com/hydrasdr/SoapyHydraSDR)是與 HydraSDR RFOne 設備連接所必需的。
        """
        return self._has_soapy_driver("hydrasdr")

    def has_soapy_afedri(self):
        """
        [SoapyAfedri](https://github.com/alexander-sholohov/SoapyAfedri) 模塊允許通過 SoapySDR 使用 Afedri SDR-Net 設備。
        """
        return self._has_soapy_driver("afedri")

    def has_soapy_lime_sdr(self):
        """
        [Lime Suite](https://github.com/myriadrf/LimeSuite) 除其他內容外，還會為 LimeSDR 設備系列安裝一個 SoapySDR 驅動。
        """
        return self._has_soapy_driver("lime")

    def has_soapy_pluto_sdr(self):
        """
        [用於 PlutoSDR 設備的 SoapySDR 模塊](https://github.com/pothosware/SoapyPlutoSDR)是與 PlutoSDR 設備連接所必需的。
        """
        return self._has_soapy_driver("plutosdr")

    def has_soapy_remote(self):
        """
        [SoapyRemote](https://github.com/pothosware/SoapyRemote/wiki) 允許使用 SoapySDRServer 的遠程 SDR 設備。
        """
        return self._has_soapy_driver("remote")

    def has_soapy_uhd(self):
        """
        [SoapyUHD](https://github.com/pothosware/SoapyUHD/wiki) 模塊允許通過 SoapySDR 使用 UHD / USRP 設備。大多數 Linux 發行版都提供 `soapysdr-module-uhd` 軟體包。
        """
        return self._has_soapy_driver("uhd")

    def has_soapy_radioberry(self):
        """
        Radioberry 是 Raspberry Pi 的 SDR 擴展板。更多信息以及 SoapySDR 模塊可在 [Radioberry GitHub 頁面](https://github.com/pa3gsb/Radioberry-2.x)獲取。
        """
        return self._has_soapy_driver("radioberry")

    def has_soapy_hackrf(self):
        """
        [SoapyHackRF](https://github.com/pothosware/SoapyHackRF/wiki) 模塊允許通過 SoapySDR 使用 HackRF。大多數 Linux 發行版都提供 `soapysdr-module-hackrf` 軟體包。
        """
        return self._has_soapy_driver("hackrf")

    def has_soapy_fcdpp(self):
        """
        [SoapyFCDPP](https://github.com/pothosware/SoapyFCDPP) 模塊允許通過 SoapySDR 使用 Funcube Dongle Pro+。
        """
        return self._has_soapy_driver("fcdpp")

    def has_soapy_bladerf(self):
        """
        [SoapyBladeRF](https://github.com/pothosware/SoapyBladeRF) 模塊允許通過 SoapySDR 使用 BladeRF 設備。大多數 Linux 發行版都提供 `soapysdr-module-bladerf` 軟體包。
        """
        return self._has_soapy_driver("bladerf")

    def has_soapy_iqfile(self):
        """
        [SoapyIQFile](https://github.com/utn-ba-rf-lab/SoapyIQFile) 模塊允許使用普通文件和管道（FIFO）文件代替天線。讀取 CF32 格式的 IQ 數據。要安裝它，請按照倉庫中的說明構建。
        """
        return self._has_soapy_driver("iqfile")

    def has_m17_demod(self):
        """
        OpenWebRX 使用 [M17 解調器](https://github.com/mobilinkd/m17-cxx-demod)解調 M17 數字語音信號。您可以從 OpenWebRX 軟體源安裝 `m17-demod` 軟體包。
        """
        return self.command_is_runnable("m17-demod", 0)

    def has_direwolf(self):
        """
        OpenWebRX 使用 [Direwolf](https://github.com/wb2osz/direwolf) 軟體數據機解碼分組無線電，並將數據上報回 APRS-IS。同一軟體也用於解碼海上 AIS 傳輸。大多數 Linux 發行版都提供 `direwolf` 軟體包。
        """
        return self.command_is_runnable("direwolf --help")

    def has_airspy_rx(self):
        """
        [Airspy Host](https://github.com/airspy/airspyone_host) 軟體是與 Airspy 設備連接所必需的。您可以在[這裡](https://github.com/airspy/airspyone_host)找到構建和安裝說明。
        """
        return self.command_is_runnable("airspy_rx --help")

    def has_wsjtx(self):
        """
        OpenWebRX 使用 [WSJT-X](https://wsjt.sourceforge.io/) 軟體套件解碼 FT8 和其他數字模式。大多數 Linux 發行版都提供 `wsjtx` 軟體包。
        """
        return reduce(and_, map(self.command_is_runnable, ["jt9", "wsprd"]), True)

    def _has_wsjtx_version(self, required_version):
        wsjt_version_regex = re.compile("^WSJT-X (.*)$")

        try:
            process = subprocess.Popen(["wsjtx_app_version", "--version"], stdout=subprocess.PIPE)
            matches = wsjt_version_regex.match(process.stdout.readline().decode())
            if matches is None:
                return False
            version = LooseVersion(matches.group(1))
            process.wait(1)
            return version >= required_version
        except (FileNotFoundError, PermissionError):
            return False

    def has_wsjtx_2_3(self):
        """
        較新的數字模式（例如 FST4、FST4）需要 [WSJT-X](https://wsjt.sourceforge.io/) 2.3 或更高版本。請使用您的 Linux 發行版提供的最新 `wsjtx` 軟體包。
        """
        return self.has_wsjtx() and self._has_wsjtx_version(LooseVersion("2.3"))

    def has_wsjtx_2_4(self):
        """
        Q65 數字模式需要 [WSJT-X](https://wsjt.sourceforge.io/) 2.4 或更高版本。請使用您的 Linux 發行版提供的最新 `wsjtx` 軟體包。
        """
        return self.has_wsjtx() and self._has_wsjtx_version(LooseVersion("2.4"))

    def has_msk144decoder(self):
        """
        OpenWebRX 使用 [MSK144 解碼器](https://github.com/alexander-sholohov/msk144decoder)解碼 MSK144 數字模式。您可以從 OpenWebRX 軟體源安裝 `msk144decoder` 軟體包。
        """
        return self.command_is_runnable("msk144decoder")

    def has_js8(self):
        """
        OpenWebRX 使用 [JS8Call](http://js8call.com/) 軟體解碼 JS8 通信。大多數 Linux 發行版都提供 `js8call` 軟體包。

        請注意，某些 JS8Call 軟體包構建不會將 `js8` 命令行解碼器添加到 $PATH 變量中。您可能需要從 `/usr/bin` 文件夾創建指向它的連結，或將其位置添加到 $PATH 變量中。
        """
        return self.command_is_runnable("js8")

    def has_js8py(self):
        """
        OpenWebRX 使用 [JS8Py](https://github.com/jketterl/js8py) 庫將二進位 JS8 消息解碼為可讀文本。您可以從 OpenWebRX 軟體源安裝 `python3-js8py` 軟體包。安裝此軟體包後別忘了重啟 OpenWebRX。
        """
        required_version = StrictVersion("0.1")
        try:
            from js8py.version import strictversion

            return strictversion >= required_version
        except ImportError:
            return False

    def has_alsa(self):
        """
        某些 SDR 接收機會將自己標識為音效卡。OpenWebRX 依賴 ALSA 庫訪問此類接收機。可以在大多數 Linux 發行版中通過安裝 `alsa-utils` 軟體包獲得。
        """
        return self.command_is_runnable("arecord --help")

    def has_rockprog(self):
        """
        `rockprog` 可執行文件是與 FiFiSDR 設備連接所必需的。您可以從[這裡](https://o28.sischa.net/fifisdr/trac/wiki/De%3Arockprog)下載並安裝它。
        """
        return self.command_is_runnable("rockprog")

    def has_freedv_rx(self):
        """
        `freedv_rx` 可執行文件是解調 FreeDV 數字傳輸所必需的。它是 `codec2` 庫構建的一部分，但默認不安裝，也不包含在 `codec2` 軟體包中。

        要獲得它，您需要從源碼編譯 'codec2'，然後手動安裝 `freedv_rx`。詳細安裝說明見 [OpenWebRX Wiki](https://github.com/jketterl/openwebrx/wiki/FreeDV-demodulator-notes)。
        """
        return self.command_is_runnable("freedv_rx")

    def has_webrx_rade_decode(self):
        """
        `webrx_rade_decode` 可執行文件是解調較新的 FreeDV RADE 數字傳輸所必需的。要獲得它，您需要從源碼編譯 [RADAE 項目](https://github.com/peterbmarks/radae_decoder)，然後手動安裝 `tools/webrx_rade_decode` 可執行文件。
        """
        return self.command_is_runnable("webrx_rade_decode")

    def has_dream(self):
        """
        OpenWebRX 使用 [Dream](https://sourceforge.net/projects/drm/) 軟體解碼 DRM 廣播。大多數 Linux 發行版提供的默認 Dream 版本不適用，因此您需要從 OpenWebRX+ 軟體源安裝專門構建的 `dream` 軟體包。
        """
        return self.command_is_runnable("dream --help", 0)

    def has_dream_2_2(self):
        """
        [Dream 2.2](https://github.com/wwek/dream) 具有一些擴展功能，例如狀態上報。安裝 Dream 2.2 後，您將能夠觀察 DRM 解碼器的工作情況，以及數據流中有哪些廣播節目可用。您可以從 OpenWebRX+ 軟體源安裝 `dream` 軟體包。
        """
        # Will be looking for the --status-socket option
        dream_status_regex = re.compile(".*--status-socket.*")
        # Look through the --help output
        try:
            process = subprocess.Popen(["dream", "--help"], stderr=subprocess.PIPE)
            while process.poll() is None:
                line = process.stderr.readline()
                if line is None:
                    # Output ended, old Dream
                    return False
                else:
                    matches = dream_status_regex.match(line.decode())
                    if matches is not None:
                        # --status-socket option supported, new Dream!
                        return True
        except Exception as e:
            # Something bad happens, probably no Dream
            return False
        # Process ended, old Dream
        return False

    def has_sddc_connector(self):
        """
        [SDDC Connector](https://github.com/jketterl/sddc_connector) 允許連接由 `libsddc` 庫驅動的 SDR 設備，例如 RX666、RX888、HF103 等。
        """
        return self._check_connector("sddc_connector", LooseVersion("0.1"))

    def has_soapy_sddc(self):
        """
        [用於 SDDC 設備的 SoapySDR 模塊](https://github.com/ik1xpv/ExtIO_sddc)可作為 `sddc_connector` 的替代方案，連接 RX666、RX888、HF103 等 SDR 設備。與 `sddc_connector` 不同，SoapySDR 模塊完全依賴 CPU，不需要 NVIDIA GPU。您需要從源碼編譯 SoapySDDC。詳細安裝說明見 [OpenWebRX Wiki](https://github.com/jketterl/openwebrx/wiki/SDDC-device-notes)。
        """
        return self._has_soapy_driver("SDDC")

    def has_hpsdr_connector(self):
        """
        [HPSDR Connector](https://github.com/jancona/hpsdrconnector) 是將 OpenWebRX 與 Hermes Lite 2、Red Pitaya 和類似聯網 SDR 設備連接所必需的。您可以從 OpenWebRX 軟體源安裝 `hpsdrconnector` 軟體包。
        """
        return self.command_is_runnable("hpsdrconnector -h")

    def has_runds_connector(self):
        """
        [RunDS Connector](https://github.com/jketterl/runds_connector) 允許通過 EB200 或 Ammos 使用 R&S 電臺。
        """
        return self._check_connector("runds_connector", LooseVersion("0.2"))

    def has_codecserver_ambe(self):
        """
        [CodecServer](https://github.com/jketterl/codecserver) 用於使用 AMBE 編解碼器解碼數字語音模式的音頻數據。此功能會同時檢查 `codecserver` 可執行文件和已配置的 AMBE 編解碼器。`codecserver` 軟體包可在 OpenWebRX 軟體源中找到。
        """
        config = Config.get()
        server = ""
        if "digital_voice_codecserver" in config:
            server = config["digital_voice_codecserver"]
        try:
            from digiham.modules import MbeSynthesizer

            return MbeSynthesizer.hasAmbe(server)
        except ImportError:
            return False
        except ConnectionError:
            return False
        except RuntimeError as e:
            logger.exception("Codecserver error while checking for AMBE support:")
            return False

    def has_dump1090(self):
        """
        OpenWebRX 通過使用 [Dump1090](https://github.com/flightaware/dump1090) 解碼器支持解碼 Mode-S 和 ADS-B 航空器通信。您可以從 OpenWebRX 軟體源安裝 `dump1090-fa-minimal` 軟體包。

        雖然存在許多 Dump1090 分支，但任何支持 `--ifile` 和 `--iformat` 參數的版本都可以工作。我們推薦使用 [FlightAware 的 Dump1090](https://github.com/flightaware/dump1090)。如果您使用其他分支，請確保 `dump1090` 命令（無後綴）運行的是所需版本。您可以使用符號連結或 [Debian alternatives 系統](https://wiki.debian.org/DebianAlternatives)來實現這一點。
        """
        return self.command_is_runnable("dump1090 --version")

    def has_dump978(self):
        """
        OpenWebRX 通過使用 [Dump978](https://github.com/flightaware/dump978) 解碼器支持解碼 UAT 航空器通信。您可以從 OpenWebRX+ 軟體源安裝 `dump978-fa-minimal` 軟體包。
        """
        return self.command_is_runnable("dump978 --version")

    def has_rtl_433(self):
        """
        OpenWebRX 通過使用 [RTL-433](https://github.com/merbanan/rtl_433) 解碼器套件支持解碼各種傳感器的 ISM 信號。大多數 Linux 發行版都提供 `rtl-433` 軟體包。
        """
        return self.command_is_runnable("rtl_433 -h")

    def has_dumphfdl(self):
        """
        OpenWebRX 通過使用 [DumpHFDL](https://github.com/szpajder/dumphfdl) 解碼器支持解碼 HFDL 航空器通信。您可以從 OpenWebRX+ 軟體源安裝 `dumphfdl` 軟體包。
        """
        return self.command_is_runnable("dumphfdl --version")

    def has_dumpvdl2(self):
        """
        OpenWebRX 通過使用 [DumpVDL2](https://github.com/szpajder/dumpvdl2) 解碼器支持解碼 VDL Mode 2 航空器通信。您可以從 OpenWebRX+ 軟體源安裝 `dumpvdl2` 軟體包。
        """
        return self.command_is_runnable("dumpvdl2 --version")

    def has_redsea(self):
        """
        OpenWebRX 使用 [RedSea](https://github.com/windytan/redsea) 解碼器從 WFM 廣播中獲取 RDS 信息。您可以從 OpenWebRX 軟體源安裝 `redsea` 軟體包。
        """
        return self.command_is_runnable("redsea --version")

    def has_csdreti(self):
        """
        要解碼 DAB 廣播信號，OpenWebRX 需要 [`csdr-eti`](https://github.com/jketterl/csdr-eti) 項目的 ETI 解碼器，以及 [`pycsdr-eti`](https://github.com/jketterl/pycsdr-eti) 的相應 Python 綁定。OpenWebRX 軟體源中的 `python3-csdr-eti` 軟體包應該就是您所需的全部。安裝此軟體包後別忘了重啟 OpenWebRX。
        """
        required_version = LooseVersion("0.0.11")

        try:
            from csdreti.modules import csdreti_version
            from csdreti.modules import version as pycsdreti_version

            return (
                LooseVersion(csdreti_version) >= required_version
                and LooseVersion(pycsdreti_version) >= required_version
            )
        except ImportError:
            return False

    def has_dablin(self):
        """
        OpenWebRX 使用 [Dablin](https://github.com/Opendigitalradio/dablin) 軟體解碼 DAB 廣播信號。大多數 Linux 發行版都提供 `dablin` 軟體包。
        """
        return self.command_is_runnable("dablin -h")

    def has_paho_mqtt(self):
        """
        OpenWebRX 使用 [paho-mqtt](https://pypi.org/project/paho-mqtt/) 庫將解碼的信號數據發送到 MQTT 代理，供第三方應用進一步處理。大多數 Linux 發行版都提供 `python3-paho-mqtt` 軟體包。安裝此軟體包後別忘了重啟 OpenWebRX。
        """
        try:
            from paho.mqtt import __version__
            return True
        except ImportError:
            return False

    def _has_acarsdec_version(self, required_version):
        acarsdec_version_regex = re.compile(r"^Acarsdec\S*\s+v?(\S+)\s+Copyright")
        try:
            process = subprocess.Popen(["acarsdec"], stderr=subprocess.PIPE)
            matches = None
            for x in range(3):
                matches = acarsdec_version_regex.match(process.stderr.readline().decode())
                if matches is not None:
                    break
            process.wait(1)
            if matches is None:
                return False
            else:
                version = LooseVersion(matches.group(1))
                return version >= required_version
        except Exception as e:
            return False

    def has_acarsdec(self):
        """
        OpenWebRX 通過使用 [AcarsDec](https://github.com/f00b4r0/acarsdec) 解碼器支持解碼 ACARS 航空器通信。您可以從 OpenWebRX+ 軟體源安裝 `acarsdec` 軟體包。
        """
        return self._has_acarsdec_version(LooseVersion("4"))

    def has_imagemagick(self):
        """
        OpenWebRX 使用 [ImageMagick](https://www.imagemagick.org/) 工具將接收的圖像轉換為 PNG 格式。大多數 Linux 發行版都提供 `imagemagick` 軟體包。
        """
        return self.command_is_runnable("convert -version")

    def has_multimon(self):
        """
        OpenWebRX 通過使用 [MultiMon-NG](https://github.com/EliasOenal/multimon-ng) 解碼器套件支持解碼 FLEX、POCSAG 和其他幾種數字模式。您可以從 OpenWebRX+ 軟體源安裝 `multimon-ng` 軟體包。
        """
        return self.command_is_runnable("multimon-ng --help")

    def has_satdump(self):
        """
        OpenWebRX 使用 [SatDump](https://github.com/SatDump/SatDump) 軟體套件接收氣象衛星傳輸。`satdump` 軟體包可從其[主頁](https://github.com/SatDump/SatDump)獲取。
        """
        return self.command_is_runnable("satdump --help")

    def has_nrsc5(self):
        """
        OpenWebRX 使用 [Nrsc5](https://github.com/theori-io/nrsc5) 工具解碼 HDRadio 廣播。您可以從 OpenWebRX+ 軟體源安裝 `nrsc5` 軟體包。
        """
        return self.command_is_runnable("nrsc5 -v")

    def has_hamlib(self):
        """
        OpenWebRX 使用 [Hamlib](https://github.com/Hamlib/Hamlib) `rigctl` 工具與外部收發信機同步頻率和調製方式。大多數 Linux 發行版都提供 `hamlib` 軟體包。
        """
        return self.command_is_runnable("rigctl -V")

    def has_csdr_skimmer(self):
        """
        OpenWebRX 使用 [CSDR Skimmer](https://github.com/luarvique/csdr-skimmer) 同時解碼多個 CW 和 RTTY 信號。您可以從 OpenWebRX+ 軟體源安裝 `csdr-skimmer` 軟體包。
        """
        return self.command_is_runnable("csdr-rttyskimmer -h")

    def has_sonde_rs(self):
        """
        OpenWebRX 使用 [Project Horus](https://github.com/projecthorus/radiosonde_auto_rx) 中的 Zilog 解碼器解碼無線電探空儀數據。您可以從 OpenWebRX+ 軟體源安裝 `sonde-decoders` 軟體包。
        """
        return self.command_is_runnable("rs41mod -h")

    def has_lorarx(self):
        """
        OpenWebRX 使用 [dxlAPRS](http://oe5dxl.hamspirit.at:8025/aprs/c/) 項目的 LoraRX 解碼器解碼 LoRa 數據。您可以從 OpenWebRX+ 軟體源安裝 `dxlaprs-lora` 軟體包。
        """
        return self.command_is_runnable("lorarx -h")

    def has_py_meshtastic(self):
        """
        OpenWebRX 使用 [Meshtastic](https://pypi.org/project/meshtastic/) Python 庫解碼 Meshtastic 流量。您可以從 OpenWebRX+ 軟體源安裝 `python3-meshtastic` 軟體包。
        """
        try:
            from meshtastic import OUR_APP_VERSION
            return True
        except ImportError:
            return False

    def has_lame(self):
        """
        OpenWebRX 使用 [LAME](https://lame.sourceforge.io/) 工具將錄製的音頻壓縮為 MP3 格式。大多數 Linux 發行版都提供 `lame` 軟體包。
        """
        return self.command_is_runnable("lame --help")

    def has_aprs_symbols(self):
        """
        OpenWebRX 使用一組 APRS 符號圖標在地圖上顯示 APRS 流量。您可以從 OpenWebRX 軟體源安裝 `aprs-symbols` 軟體包。
        """
        return os.path.isdir("/usr/share/aprs-symbols")

    def has_tetrarx(self):
        """
        OpenWebRX 使用 [dxlAPRS](http://oe5dxl.hamspirit.at:8025/aprs/c) 項目的 TetraRX 解碼器解碼 TETRA 信號。編譯並安裝它，將 `tetrarx` 二進位文件放入您的 PATH（例如 /usr/local/bin）。
        """
        return self.command_is_runnable("tetrarx -h")

    def has_whisper(self):
        """
        OpenWebRX 使用 [Whisper.cpp](https://github.com/ggml-org/whisper.cpp) 工具轉寫和翻譯語音傳輸。請在設置中配置您的 Whisper 伺服器 URL。
        """
        url = Config.get()["speech_url"]
        return url is not None and url
