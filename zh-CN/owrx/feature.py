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
        OpenWebRX 使用 [CSDR](https://github.com/jketterl/csdr) 项目提供的解调器和流水线工具。此外还必须安装 [PyCSDR](https://github.com/jketterl/pycsdr)，以提供 CSDR 的 Python 绑定。OpenWebRX 软件源中的 `python3-csdr` 软件包应该就是您所需的全部。安装此软件包后别忘了重启 OpenWebRX。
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
        Nmux 是 [CSDR](https://github.com/jketterl/csdr) 项目提供的工具，用于 IQ 数据流的内部分路复用。您可以从 OpenWebRX 软件源安装 `nmux` 软件包。
        """
        return self.command_is_runnable("nmux --help")

    def has_perseustest(self):
        """
        要使用 Microtelecom Perseus HF 接收机，请[下载](https://github.com/Microtelecom/libperseus-sdr/releases/download/v0.8.2/libperseus_sdr-0.8.2.tar.gz)、编译并安装 `libperseus-sdr` 库和工具：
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
        OpenWebRX 使用 [DigiHAM](https://github.com/jketterl/digiham) 库处理数字语音模式。此外还必须安装 [PyDigiHAM](https://github.com/jketterl/pydigiham)，以提供 DigiHAM 的 Python 绑定。OpenWebRX 软件源中的 `python3-digiham` 软件包应该就是您所需的全部。安装此软件包后别忘了重启 OpenWebRX。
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
        [OWRX Connector](https://github.com/jketterl/owrx_connector) 提供 RTL-SDR 硬件与 OpenWebRX 之间的直接接口。您可以从 OpenWebRX 软件源安装 `owrx-connector` 软件包。
        """
        return self._check_owrx_connector("rtl_connector")

    def has_rtl_tcp_connector(self):
        """
        [OWRX Connector](https://github.com/jketterl/owrx_connector) 提供联网的 RTL-SDR 硬件与 OpenWebRX 之间的直接接口。您可以从 OpenWebRX 软件源安装 `owrx-connector` 软件包。
        """
        return self._check_owrx_connector("rtl_tcp_connector")

    def has_soapy_connector(self):
        """
        [OWRX Connector](https://github.com/jketterl/owrx_connector) 提供 Soapy SDR API 与 OpenWebRX 之间的直接接口。您可以从 OpenWebRX 软件源安装 `owrx-connector` 软件包。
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
        [用于 RTL-SDR 设备的 SoapySDR 模块](https://github.com/pothosware/SoapyRTLSDR/wiki)可作为 rtl_connector 的替代方案。它还提供对直接采样模式的支持。大多数 Linux 发行版都提供 `soapysdr-module-rtlsdr` 软件包。
        """
        return self._has_soapy_driver("rtlsdr")

    def has_soapy_sdrplay(self):
        """
        [用于 SDRPlay 设备的 SoapySDR 模块](https://github.com/SDRplay/SoapySDRPlay)是与 SDRPlay 设备（RSP1*、RSP2*、RSPdx、RSPduo 等）连接所必需的。您可以从 OpenWebRX+ 软件源安装 `soapysdr-module-sdrplay3` 软件包。您还需要从制造商处手动安装最新版 [SDRPlay APIv3 库](https://www.sdrplay.com/api/)。
        """
        return self._has_soapy_driver("sdrplay")

    def has_soapy_sx(self):
        """
        [用于 SXceiver 的 SoapySX 模块](https://github.com/tejeez/sxxcvr)是与 OH2EAT 官方 SXceiver 以及其他基于 SX1255 IQ 收发信机 IC 的 Raspberry Pi HAT（也可能包括其他板卡）连接所必需的。您可以从给定的源码编译它们，同时还需要 Raspberry Pi 所需的 DTOverlay 模块。
        """
        return self._has_soapy_driver("sx")

    def has_soapy_elad(self):
        """
        [用于 ELAD 设备的 SoapySDR 模块](https://github.com/DisagioDigitale/SoapyELAD)是与 ELAD FDM-S2 硬件连接所必需的。
        """
        return self._has_soapy_driver("elad")

    def has_soapy_mirics(self):
        """
        [用于 Mirics 设备的 SoapySDR 模块](https://github.com/ericek111/SoapyMiri)是与基于 Mirics 的硬件（MSi001 + MSi2500）连接所必需的。您还需要安装 [libmirisdr-5](https://github.com/ericek111/libmirisdr-5) 库。
        """
        return self._has_soapy_driver("soapyMiri")

    def has_soapy_malahit_rr(self):
        """
        [用于 Malahit Remote Radio 的 SoapySDR 模块](https://github.com/luarvique/SoapyMalahitR1)是与 Malahit-R1 设备连接所必需的。您可以从 OpenWebRX+ 软件源安装 `soapysdr-module-malahit-rr` 软件包。
        """
        return self._has_soapy_driver("malahitrr")

    def has_soapy_airspy(self):
        """
        [用于 Airspy 设备的 SoapySDR 模块](https://github.com/pothosware/SoapyAirspy/wiki)是与 Airspy 设备（Airspy R2、Airspy Mini 等）连接所必需的。大多数 Linux 发行版都提供 `soapysdr-module-airspy` 软件包。
        """
        return self._has_soapy_driver("airspy")

    def has_soapy_airspyhf(self):
        """
        [用于 AirspyHF 设备的 SoapySDR 模块](https://github.com/pothosware/SoapyAirspyHF/wiki)是与 Airspy HF 设备（Airspy HF+、Airspy HF Discovery 等）连接所必需的。
        """
        return self._has_soapy_driver("airspyhf")

    def has_soapy_hydrasdr(self):
        """
        [用于 RFOne 设备的 SoapySDR 模块](https://github.com/hydrasdr/SoapyHydraSDR)是与 HydraSDR RFOne 设备连接所必需的。
        """
        return self._has_soapy_driver("hydrasdr")

    def has_soapy_afedri(self):
        """
        [SoapyAfedri](https://github.com/alexander-sholohov/SoapyAfedri) 模块允许通过 SoapySDR 使用 Afedri SDR-Net 设备。
        """
        return self._has_soapy_driver("afedri")

    def has_soapy_lime_sdr(self):
        """
        [Lime Suite](https://github.com/myriadrf/LimeSuite) 除其他内容外，还会为 LimeSDR 设备系列安装一个 SoapySDR 驱动。
        """
        return self._has_soapy_driver("lime")

    def has_soapy_pluto_sdr(self):
        """
        [用于 PlutoSDR 设备的 SoapySDR 模块](https://github.com/pothosware/SoapyPlutoSDR)是与 PlutoSDR 设备连接所必需的。
        """
        return self._has_soapy_driver("plutosdr")

    def has_soapy_remote(self):
        """
        [SoapyRemote](https://github.com/pothosware/SoapyRemote/wiki) 允许使用 SoapySDRServer 的远程 SDR 设备。
        """
        return self._has_soapy_driver("remote")

    def has_soapy_uhd(self):
        """
        [SoapyUHD](https://github.com/pothosware/SoapyUHD/wiki) 模块允许通过 SoapySDR 使用 UHD / USRP 设备。大多数 Linux 发行版都提供 `soapysdr-module-uhd` 软件包。
        """
        return self._has_soapy_driver("uhd")

    def has_soapy_radioberry(self):
        """
        Radioberry 是 Raspberry Pi 的 SDR 扩展板。更多信息以及 SoapySDR 模块可在 [Radioberry GitHub 页面](https://github.com/pa3gsb/Radioberry-2.x)获取。
        """
        return self._has_soapy_driver("radioberry")

    def has_soapy_hackrf(self):
        """
        [SoapyHackRF](https://github.com/pothosware/SoapyHackRF/wiki) 模块允许通过 SoapySDR 使用 HackRF。大多数 Linux 发行版都提供 `soapysdr-module-hackrf` 软件包。
        """
        return self._has_soapy_driver("hackrf")

    def has_soapy_fcdpp(self):
        """
        [SoapyFCDPP](https://github.com/pothosware/SoapyFCDPP) 模块允许通过 SoapySDR 使用 Funcube Dongle Pro+。
        """
        return self._has_soapy_driver("fcdpp")

    def has_soapy_bladerf(self):
        """
        [SoapyBladeRF](https://github.com/pothosware/SoapyBladeRF) 模块允许通过 SoapySDR 使用 BladeRF 设备。大多数 Linux 发行版都提供 `soapysdr-module-bladerf` 软件包。
        """
        return self._has_soapy_driver("bladerf")

    def has_soapy_iqfile(self):
        """
        [SoapyIQFile](https://github.com/utn-ba-rf-lab/SoapyIQFile) 模块允许使用普通文件和管道（FIFO）文件代替天线。读取 CF32 格式的 IQ 数据。要安装它，请按照仓库中的说明构建。
        """
        return self._has_soapy_driver("iqfile")

    def has_m17_demod(self):
        """
        OpenWebRX 使用 [M17 解调器](https://github.com/mobilinkd/m17-cxx-demod)解调 M17 数字语音信号。您可以从 OpenWebRX 软件源安装 `m17-demod` 软件包。
        """
        return self.command_is_runnable("m17-demod", 0)

    def has_direwolf(self):
        """
        OpenWebRX 使用 [Direwolf](https://github.com/wb2osz/direwolf) 软件调制解调器解码分组无线电，并将数据上报回 APRS-IS。同一软件也用于解码海上 AIS 传输。大多数 Linux 发行版都提供 `direwolf` 软件包。
        """
        return self.command_is_runnable("direwolf --help")

    def has_airspy_rx(self):
        """
        [Airspy Host](https://github.com/airspy/airspyone_host) 软件是与 Airspy 设备连接所必需的。您可以在[这里](https://github.com/airspy/airspyone_host)找到构建和安装说明。
        """
        return self.command_is_runnable("airspy_rx --help")

    def has_wsjtx(self):
        """
        OpenWebRX 使用 [WSJT-X](https://wsjt.sourceforge.io/) 软件套件解码 FT8 和其他数字模式。大多数 Linux 发行版都提供 `wsjtx` 软件包。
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
        较新的数字模式（例如 FST4、FST4）需要 [WSJT-X](https://wsjt.sourceforge.io/) 2.3 或更高版本。请使用您的 Linux 发行版提供的最新 `wsjtx` 软件包。
        """
        return self.has_wsjtx() and self._has_wsjtx_version(LooseVersion("2.3"))

    def has_wsjtx_2_4(self):
        """
        Q65 数字模式需要 [WSJT-X](https://wsjt.sourceforge.io/) 2.4 或更高版本。请使用您的 Linux 发行版提供的最新 `wsjtx` 软件包。
        """
        return self.has_wsjtx() and self._has_wsjtx_version(LooseVersion("2.4"))

    def has_msk144decoder(self):
        """
        OpenWebRX 使用 [MSK144 解码器](https://github.com/alexander-sholohov/msk144decoder)解码 MSK144 数字模式。您可以从 OpenWebRX 软件源安装 `msk144decoder` 软件包。
        """
        return self.command_is_runnable("msk144decoder")

    def has_js8(self):
        """
        OpenWebRX 使用 [JS8Call](http://js8call.com/) 软件解码 JS8 通信。大多数 Linux 发行版都提供 `js8call` 软件包。

        请注意，某些 JS8Call 软件包构建不会将 `js8` 命令行解码器添加到 $PATH 变量中。您可能需要从 `/usr/bin` 文件夹创建指向它的链接，或将其位置添加到 $PATH 变量中。
        """
        return self.command_is_runnable("js8")

    def has_js8py(self):
        """
        OpenWebRX 使用 [JS8Py](https://github.com/jketterl/js8py) 库将二进制 JS8 消息解码为可读文本。您可以从 OpenWebRX 软件源安装 `python3-js8py` 软件包。安装此软件包后别忘了重启 OpenWebRX。
        """
        required_version = StrictVersion("0.1")
        try:
            from js8py.version import strictversion

            return strictversion >= required_version
        except ImportError:
            return False

    def has_alsa(self):
        """
        某些 SDR 接收机会将自己标识为声卡。OpenWebRX 依赖 ALSA 库访问此类接收机。可以在大多数 Linux 发行版中通过安装 `alsa-utils` 软件包获得。
        """
        return self.command_is_runnable("arecord --help")

    def has_rockprog(self):
        """
        `rockprog` 可执行文件是与 FiFiSDR 设备连接所必需的。您可以从[这里](https://o28.sischa.net/fifisdr/trac/wiki/De%3Arockprog)下载并安装它。
        """
        return self.command_is_runnable("rockprog")

    def has_freedv_rx(self):
        """
        `freedv_rx` 可执行文件是解调 FreeDV 数字传输所必需的。它是 `codec2` 库构建的一部分，但默认不安装，也不包含在 `codec2` 软件包中。

        要获得它，您需要从源码编译 'codec2'，然后手动安装 `freedv_rx`。详细安装说明见 [OpenWebRX Wiki](https://github.com/jketterl/openwebrx/wiki/FreeDV-demodulator-notes)。
        """
        return self.command_is_runnable("freedv_rx")

    def has_webrx_rade_decode(self):
        """
        `webrx_rade_decode` 可执行文件是解调较新的 FreeDV RADE 数字传输所必需的。要获得它，您需要从源码编译 [RADAE 项目](https://github.com/peterbmarks/radae_decoder)，然后手动安装 `tools/webrx_rade_decode` 可执行文件。
        """
        return self.command_is_runnable("webrx_rade_decode")

    def has_dream(self):
        """
        OpenWebRX 使用 [Dream](https://sourceforge.net/projects/drm/) 软件解码 DRM 广播。大多数 Linux 发行版提供的默认 Dream 版本不适用，因此您需要从 OpenWebRX+ 软件源安装专门构建的 `dream` 软件包。
        """
        return self.command_is_runnable("dream --help", 0)

    def has_dream_2_2(self):
        """
        [Dream 2.2](https://github.com/wwek/dream) 具有一些扩展功能，例如状态上报。安装 Dream 2.2 后，您将能够观察 DRM 解码器的工作情况，以及数据流中有哪些广播节目可用。您可以从 OpenWebRX+ 软件源安装 `dream` 软件包。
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
        [SDDC Connector](https://github.com/jketterl/sddc_connector) 允许连接由 `libsddc` 库驱动的 SDR 设备，例如 RX666、RX888、HF103 等。
        """
        return self._check_connector("sddc_connector", LooseVersion("0.1"))

    def has_soapy_sddc(self):
        """
        [用于 SDDC 设备的 SoapySDR 模块](https://github.com/ik1xpv/ExtIO_sddc)可作为 `sddc_connector` 的替代方案，连接 RX666、RX888、HF103 等 SDR 设备。与 `sddc_connector` 不同，SoapySDR 模块完全依赖 CPU，不需要 NVIDIA GPU。您需要从源码编译 SoapySDDC。详细安装说明见 [OpenWebRX Wiki](https://github.com/jketterl/openwebrx/wiki/SDDC-device-notes)。
        """
        return self._has_soapy_driver("SDDC")

    def has_hpsdr_connector(self):
        """
        [HPSDR Connector](https://github.com/jancona/hpsdrconnector) 是将 OpenWebRX 与 Hermes Lite 2、Red Pitaya 和类似联网 SDR 设备连接所必需的。您可以从 OpenWebRX 软件源安装 `hpsdrconnector` 软件包。
        """
        return self.command_is_runnable("hpsdrconnector -h")

    def has_runds_connector(self):
        """
        [RunDS Connector](https://github.com/jketterl/runds_connector) 允许通过 EB200 或 Ammos 使用 R&S 电台。
        """
        return self._check_connector("runds_connector", LooseVersion("0.2"))

    def has_codecserver_ambe(self):
        """
        [CodecServer](https://github.com/jketterl/codecserver) 用于使用 AMBE 编解码器解码数字语音模式的音频数据。此功能会同时检查 `codecserver` 可执行文件和已配置的 AMBE 编解码器。`codecserver` 软件包可在 OpenWebRX 软件源中找到。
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
        OpenWebRX 通过使用 [Dump1090](https://github.com/flightaware/dump1090) 解码器支持解码 Mode-S 和 ADS-B 航空器通信。您可以从 OpenWebRX 软件源安装 `dump1090-fa-minimal` 软件包。

        虽然存在许多 Dump1090 分支，但任何支持 `--ifile` 和 `--iformat` 参数的版本都可以工作。我们推荐使用 [FlightAware 的 Dump1090](https://github.com/flightaware/dump1090)。如果您使用其他分支，请确保 `dump1090` 命令（无后缀）运行的是所需版本。您可以使用符号链接或 [Debian alternatives 系统](https://wiki.debian.org/DebianAlternatives)来实现这一点。
        """
        return self.command_is_runnable("dump1090 --version")

    def has_dump978(self):
        """
        OpenWebRX 通过使用 [Dump978](https://github.com/flightaware/dump978) 解码器支持解码 UAT 航空器通信。您可以从 OpenWebRX+ 软件源安装 `dump978-fa-minimal` 软件包。
        """
        return self.command_is_runnable("dump978 --version")

    def has_rtl_433(self):
        """
        OpenWebRX 通过使用 [RTL-433](https://github.com/merbanan/rtl_433) 解码器套件支持解码各种传感器的 ISM 信号。大多数 Linux 发行版都提供 `rtl-433` 软件包。
        """
        return self.command_is_runnable("rtl_433 -h")

    def has_dumphfdl(self):
        """
        OpenWebRX 通过使用 [DumpHFDL](https://github.com/szpajder/dumphfdl) 解码器支持解码 HFDL 航空器通信。您可以从 OpenWebRX+ 软件源安装 `dumphfdl` 软件包。
        """
        return self.command_is_runnable("dumphfdl --version")

    def has_dumpvdl2(self):
        """
        OpenWebRX 通过使用 [DumpVDL2](https://github.com/szpajder/dumpvdl2) 解码器支持解码 VDL Mode 2 航空器通信。您可以从 OpenWebRX+ 软件源安装 `dumpvdl2` 软件包。
        """
        return self.command_is_runnable("dumpvdl2 --version")

    def has_redsea(self):
        """
        OpenWebRX 使用 [RedSea](https://github.com/windytan/redsea) 解码器从 WFM 广播中获取 RDS 信息。您可以从 OpenWebRX 软件源安装 `redsea` 软件包。
        """
        return self.command_is_runnable("redsea --version")

    def has_csdreti(self):
        """
        要解码 DAB 广播信号，OpenWebRX 需要 [`csdr-eti`](https://github.com/jketterl/csdr-eti) 项目的 ETI 解码器，以及 [`pycsdr-eti`](https://github.com/jketterl/pycsdr-eti) 的相应 Python 绑定。OpenWebRX 软件源中的 `python3-csdr-eti` 软件包应该就是您所需的全部。安装此软件包后别忘了重启 OpenWebRX。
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
        OpenWebRX 使用 [Dablin](https://github.com/Opendigitalradio/dablin) 软件解码 DAB 广播信号。大多数 Linux 发行版都提供 `dablin` 软件包。
        """
        return self.command_is_runnable("dablin -h")

    def has_paho_mqtt(self):
        """
        OpenWebRX 使用 [paho-mqtt](https://pypi.org/project/paho-mqtt/) 库将解码的信号数据发送到 MQTT 代理，供第三方应用进一步处理。大多数 Linux 发行版都提供 `python3-paho-mqtt` 软件包。安装此软件包后别忘了重启 OpenWebRX。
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
        OpenWebRX 通过使用 [AcarsDec](https://github.com/f00b4r0/acarsdec) 解码器支持解码 ACARS 航空器通信。您可以从 OpenWebRX+ 软件源安装 `acarsdec` 软件包。
        """
        return self._has_acarsdec_version(LooseVersion("4"))

    def has_imagemagick(self):
        """
        OpenWebRX 使用 [ImageMagick](https://www.imagemagick.org/) 工具将接收的图像转换为 PNG 格式。大多数 Linux 发行版都提供 `imagemagick` 软件包。
        """
        return self.command_is_runnable("convert -version")

    def has_multimon(self):
        """
        OpenWebRX 通过使用 [MultiMon-NG](https://github.com/EliasOenal/multimon-ng) 解码器套件支持解码 FLEX、POCSAG 和其他几种数字模式。您可以从 OpenWebRX+ 软件源安装 `multimon-ng` 软件包。
        """
        return self.command_is_runnable("multimon-ng --help")

    def has_satdump(self):
        """
        OpenWebRX 使用 [SatDump](https://github.com/SatDump/SatDump) 软件套件接收气象卫星传输。`satdump` 软件包可从其[主页](https://github.com/SatDump/SatDump)获取。
        """
        return self.command_is_runnable("satdump --help")

    def has_nrsc5(self):
        """
        OpenWebRX 使用 [Nrsc5](https://github.com/theori-io/nrsc5) 工具解码 HDRadio 广播。您可以从 OpenWebRX+ 软件源安装 `nrsc5` 软件包。
        """
        return self.command_is_runnable("nrsc5 -v")

    def has_hamlib(self):
        """
        OpenWebRX 使用 [Hamlib](https://github.com/Hamlib/Hamlib) `rigctl` 工具与外部收发信机同步频率和调制方式。大多数 Linux 发行版都提供 `hamlib` 软件包。
        """
        return self.command_is_runnable("rigctl -V")

    def has_csdr_skimmer(self):
        """
        OpenWebRX 使用 [CSDR Skimmer](https://github.com/luarvique/csdr-skimmer) 同时解码多个 CW 和 RTTY 信号。您可以从 OpenWebRX+ 软件源安装 `csdr-skimmer` 软件包。
        """
        return self.command_is_runnable("csdr-rttyskimmer -h")

    def has_sonde_rs(self):
        """
        OpenWebRX 使用 [Project Horus](https://github.com/projecthorus/radiosonde_auto_rx) 中的 Zilog 解码器解码无线电探空仪数据。您可以从 OpenWebRX+ 软件源安装 `sonde-decoders` 软件包。
        """
        return self.command_is_runnable("rs41mod -h")

    def has_lorarx(self):
        """
        OpenWebRX 使用 [dxlAPRS](http://oe5dxl.hamspirit.at:8025/aprs/c/) 项目的 LoraRX 解码器解码 LoRa 数据。您可以从 OpenWebRX+ 软件源安装 `dxlaprs-lora` 软件包。
        """
        return self.command_is_runnable("lorarx -h")

    def has_py_meshtastic(self):
        """
        OpenWebRX 使用 [Meshtastic](https://pypi.org/project/meshtastic/) Python 库解码 Meshtastic 流量。您可以从 OpenWebRX+ 软件源安装 `python3-meshtastic` 软件包。
        """
        try:
            from meshtastic import OUR_APP_VERSION
            return True
        except ImportError:
            return False

    def has_lame(self):
        """
        OpenWebRX 使用 [LAME](https://lame.sourceforge.io/) 工具将录制的音频压缩为 MP3 格式。大多数 Linux 发行版都提供 `lame` 软件包。
        """
        return self.command_is_runnable("lame --help")

    def has_aprs_symbols(self):
        """
        OpenWebRX 使用一组 APRS 符号图标在地图上显示 APRS 流量。您可以从 OpenWebRX 软件源安装 `aprs-symbols` 软件包。
        """
        return os.path.isdir("/usr/share/aprs-symbols")

    def has_tetrarx(self):
        """
        OpenWebRX 使用 [dxlAPRS](http://oe5dxl.hamspirit.at:8025/aprs/c) 项目的 TetraRX 解码器解码 TETRA 信号。编译并安装它，将 `tetrarx` 二进制文件放入您的 PATH（例如 /usr/local/bin）。
        """
        return self.command_is_runnable("tetrarx -h")

    def has_whisper(self):
        """
        OpenWebRX 使用 [Whisper.cpp](https://github.com/ggml-org/whisper.cpp) 工具转写和翻译语音传输。请在设置中配置您的 Whisper 服务器 URL。
        """
        url = Config.get()["speech_url"]
        return url is not None and url
