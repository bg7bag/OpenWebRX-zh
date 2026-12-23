from owrx.controllers.admin import AuthorizationMixin
from owrx.controllers.template import WebpageController
from owrx.breadcrumb import Breadcrumb, BreadcrumbItem, BreadcrumbMixin
from owrx.client import ClientRegistry
from owrx.config import Config

from datetime import datetime

import json
import re

import logging

logger = logging.getLogger(__name__)


class ClientController(AuthorizationMixin, WebpageController):
    def indexAction(self):
        self.serve_template("clients.html", **self.template_variables())

    def template_variables(self):
        variables = super().template_variables()
        variables["clients"] = self.renderClients()
        return variables

    @staticmethod
    def renderClients():
        return """
                <table class='table'>
                    <tr>
                        <th>IP 地址</th>
                        <th>聊天名称</th>
                        <th>SDR 配置方案</th>
                        <th>本地时间</th>
                        <th>操作</th>
                    </tr>
                    {clients}
                    <tr>
                        <td></td>
                        <td></td>
                        <td></td>
                        <td colspan="2" style="text-align:right;">
                            封禁时长
                            <select id="ban-minutes">
                                <option value="15">15 分钟</option>
                                <option value="30">30 分钟</option>
                                <option value="60">1 小时</option>
                                <option value="180">3 小时</option>
                                <option value="360">6 小时</option>
                                <option value="720">12 小时</option>
                                <option value="1440">1 天</option>
                                <option value="1000000000">永久</option>
                            </select>
                        </td>
                    </tr>
                </table>
        """.format(
            clients="".join(ClientController.renderClient(c) for c in ClientRegistry.getSharedInstance().listAll())
        )

    @staticmethod
    def renderClient(c):
        dt = datetime.now() - c["ts"]
        ts = c["ts"].strftime("%H:%M:%S") if abs(dt.days) <= 1 else '很久以前'
        return "<tr><td>{0}</td><td>{1}</td><td>{2}</td><td>{3} {4}</td><td>{5}</td></tr>".format(
            ClientController.renderIp(c["ip"]),
            c["name"] if "name" in c else "",
            '已封禁' if c["ban"] else c["sdr"] + " " + c["band"] if "sdr" in c else "n/a",
            '至' if c["ban"] else '自',
            ts,
            ClientController.renderButtons(c)
        )

    @staticmethod
    def renderIp(ip):
        pm = Config.get()
        ip = re.sub("^::ffff:", "", ip)
        return """
            <a href="{0}" target="_blank">{1}</a>
        """.format(pm["geoip_url"].format(ip), ip)

    @staticmethod
    def renderButtons(c):
        action = "unban" if c["ban"] else "ban"
        label = "解除封禁" if c["ban"] else "封禁"
        return """
            <button type="button" class="btn btn-sm btn-danger client-{0}" value="{1}">{2}</button>
        """.format(action, c["ip"], label)

    def ban(self):
        try:
            data = json.loads(self.get_body().decode("utf-8"))
            mins = int(data["mins"]) if "mins" in data else 0
            if "ip" in data and mins > 0:
                logger.info("Banning {0} for {1} minutes".format(data["ip"], mins))
                ClientRegistry.getSharedInstance().banIp(data["ip"], mins)
            self.send_response("{}", content_type="application/json", code=200)
        except Exception as e:
            logger.debug("ban(): " + str(e))
            self.send_response("{}", content_type="application/json", code=400)

    def unban(self):
        try:
            data = json.loads(self.get_body().decode("utf-8"))
            if "ip" in data:
                logger.info("Unbanning {0}".format(data["ip"]))
                ClientRegistry.getSharedInstance().unbanIp(data["ip"])
            self.send_response("{}", content_type="application/json", code=200)
        except Exception as e:
            logger.debug("unban(): " + str(e))
            self.send_response("{}", content_type="application/json", code=400)

    def broadcast(self):
        try:
            data = json.loads(self.get_body().decode("utf-8"))
            text = data["text"].strip() if "text" in data else ""
            if len(text) > 0:
                logger.info("Broadcasting '{0}' to all clients".format(text))
                ClientRegistry.getSharedInstance().broadcastAdminMessage(text)
            self.send_response("{}", content_type="application/json", code=200)
        except Exception as e:
            logger.debug("broadcast(): " + str(e))
            self.send_response("{}", content_type="application/json", code=400)
