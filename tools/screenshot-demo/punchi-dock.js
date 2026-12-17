/*
 * Optional: swap the plain dock for Punchi Dock Remastered
 * (https://github.com/PunchiSoft/punchi-dock-remastered, GPL-3.0), the dock the
 * author uses. Run it after layout.js, in place of dock-right.js. It needs the
 * plasmoid in the demo home (see README.md) and DEMO_HOME replaced with the demo
 * home folder, which `sed` does on the way in.
 *
 * The dock holds generic apps, a divider, the open apps, a divider, two fan
 * folders (Downloads and Pictures, from the demo home), a divider, then the
 * recent apps. Same order as the author's own dock.
 */

var HOME = "DEMO_HOME";

function app(name, icon, command, storageId, appId) {
    return { type: "app", name: name, icon: icon, command: command, storageId: storageId, appId: appId };
}

function folder(name, icon, path) {
    return {
        type: "folder", name: name, icon: icon, layout: "fan", sourceType: "folder",
        sourcePath: path, sortMode: "modified", apps: [], columns: 3, rows: 0,
        innerIconSize: 48, showLabels: true, closeOnLaunch: true,
    };
}

var ITEMS = [
    app("Dolphin", "org.kde.dolphin", "dolphin", "org.kde.dolphin.desktop", "org.kde.dolphin"),
    app("System Settings", "preferences-system", "systemsettings", "systemsettings.desktop", "systemsettings"),
    app("Konsole", "utilities-terminal", "konsole", "org.kde.konsole.desktop", "org.kde.konsole"),
    { type: "separator" },
    { type: "dynamic-applications", name: "Open applications" },
    { type: "separator" },
    folder("Downloads", "folder-downloads", HOME + "/Downloads"),
    folder("Pictures", "folder-pictures", HOME + "/Pictures"),
    { type: "separator" },
    { type: "recent-applications", name: "Recent applications" },
];

var ps = panels();
for (var i = 0; i < ps.length; i++) {
    var ws = ps[i].widgets();
    var isDock = false;
    for (var j = 0; j < ws.length; j++) {
        if (ws[j].type === "org.kde.plasma.icontasks") {
            ws[j].remove();
            isDock = true;
        }
    }
    if (!isDock) {
        continue;
    }
    ps[i].location = "right";
    ps[i].alignment = "center";
    ps[i].height = 59;
    var dock = ps[i].addWidget("org.kde.plasma.punchi-dock-remastered");
    dock.currentConfigGroup = ["General"];
    dock.writeConfig("dockItemsJson", JSON.stringify(ITEMS));
    dock.writeConfig("iconSize", 28);
    dock.writeConfig("hoverScale", 1.65);
    dock.writeConfig("showActiveTasks", true);
    dock.writeConfig("windowPreviewStyle", "none");
    dock.currentConfigGroup = ["Mouse"];
    dock.writeConfig("hoverAnimation", "axisZoom");
    dock.reloadConfig();
}
