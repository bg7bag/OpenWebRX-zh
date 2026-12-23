/**
 * OpenWebRx+ Plugin loader
 *
 * You should load your plugins in "plugins/{type}/init.js",
 * where {type} is 'receiver' or 'map'.
 * See the init.js.sample.
 * And check the "plugins/{type}/example" folder for example plugin.
 */

// Wait for the page to load, then load the plugins.
$(document).ready(function () {
    // detect which plugins to load
    Plugins._type = (typeof mapManager !== 'undefined') ? 'map' : 'receiver';
    Plugins.init();
});

// Initialize the Plugins class and some defaults
Plugins._initialized = false;
Plugins._version = 0.1; // version of the plugin sub-system (keep it float)
Plugins._enable_debug = false; // print debug to the console


// Load plugin
Plugins.load = async function (name) {
    var path = 'static/plugins/' + Plugins._type + "/" + name + "/";
    var remote = false;

    // check if we are loading an url
    if (name.toLowerCase().startsWith('https://') || name.toLowerCase().startsWith('http://')) {
        path = name;
        name = path.split('/').pop().split('.').slice(0, -1);
        path = path.split('/').slice(0, -1).join('/') + '/';
        remote = true;
    }

    if (name in Plugins) {
        console.warn(Plugins._banner(name) + '已加載' + (Plugins[name]._script_loaded ? '，來源：' + Plugins[name]._script_loaded : ''));
        return;
    }

    Plugins._debug(Plugins._banner(name) + '正在加載。');

    var script_src = path + name + ".js";
    var style_src = path + name + '.css';

    // init plugin object with defaults
    Plugins[name] = {
        _version       : 0,
        _script_loaded : false,
        _style_loaded  : false,
        _remote        : remote
    };


    // try to load the plugin
    try {
        await Plugins._load_script(script_src);
    } catch (e) {
        // plugin cannot be loaded
        Plugins._debug(Plugins._banner(name) + '無法加載（不存在或存在錯誤）。');
        return;
    }

    // plugin script loaded successfully
    Plugins[name]._script_loaded = script_src;

    // check if the plugin has init() method and execute it
    // await handles both sync (returns bool) and async (returns Promise) init()
    if (typeof Plugins[name].init === 'function') {
        if (!await Plugins[name].init()) {
            console.error(Plugins._banner(name) + '無法初始化。');
            return;
        }
    }

    // check if plugin has set the 'no_css', otherwise, load the plugin css style
    // CSS is loaded in parallel — it does not block plugin functionality
    if (!('no_css' in Plugins[name])) {
        Plugins._load_style(style_src).then(function () {
            Plugins[name]._style_loaded = style_src;
            Plugins._debug(Plugins._banner(name) + '已加載。');
        }).catch(function () {
            console.warn(Plugins._banner(name) + '腳本已加載，但未找到 CSS。');
        });
    } else {
        // plugin has no_css
        Plugins._debug(Plugins._banner(name) + '已加載。');
    }
}

// Check if plugin is loaded
Plugins.isLoaded = function (name, version = 0) {
    if (typeof(Plugins[name]) === 'object') {
        return (Plugins[name]._script_loaded && Plugins[name]._version >= version);
    }

    return false;
}

// Initialize plugin loading. We should load the init.js for the {type}. This init() is called onDomReady.
Plugins.init = function () {
    Plugins._debug("正在加載 " + Plugins._type + " 插件。");

    // load the init.js for the {type}... user should load their plugins there.
    Plugins._load_script('static/plugins/' + Plugins._type + "/init.js").then(function () {
        Plugins._initialized = true;
    }).catch(function () {
        Plugins._debug('沒有要加載的插件。');
    })
}

// ---------------------------------------------------------------------------

// internal utility methods
Plugins._load_script = function (src) {
    return new Promise(function (resolve, reject) {
        var script = document.createElement('script');
        script.onload = resolve;
        script.onerror = reject;
        script.src = src;
        document.head.appendChild(script);
    });
}

Plugins._load_style = function (src) {
    return new Promise(function (resolve, reject) {
        var style = document.createElement('link');
        style.onload = resolve;
        style.onerror = reject;
        style.href = src;
        style.type = 'text/css';
        style.rel = 'stylesheet';
        document.head.appendChild(style);
    });
}

Plugins._debug = function (msg) {
    if (Plugins._enable_debug) console.debug(msg);
}

Plugins._banner = function (name) {
    return '插件：' + (Plugins[name] && Plugins[name]._remote ? '[遠程]' : '[本地]') + ' "' + name + '" ';
}
