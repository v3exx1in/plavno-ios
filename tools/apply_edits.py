import sys,re,collections
R=sys.argv[1]+'/'
files={}
def ed(p,*pairs):
    s=files.get(p) or open(R+p,encoding='utf-8',newline='').read()
    for x in pairs:
        old,new=x[0],x[1]; n=x[2] if len(x)>2 else 1
        c=s.count(old)
        if c!=n: sys.exit(f'{p}: ждал {n}, нашёл {c}: {old[:90]!r}')
        s=s.replace(old,new)
    files[p]=s
C='submodules/Display/Source/NavigationTransitionCoordinator.swift'
ed(C,
('    var fraction: CGFloat\n}\n','    var fraction: CGFloat\n    /// Plavno: масштаб, поворот и прозрачность экранов; nil — обычный сдвиг iOS.\n    var pose: PlavnoPose? = nil\n}\n'),
('    let isFlat: Bool\n    let topNode','    let isFlat: Bool\n    /// Стиль запоминается на весь переход: смена настройки на ходу его не ломает.\n    private var plavnoStyle: PlavnoTransitionStyle?\n    let topNode'),
('        self.isFlat = isFlat\n','        self.isFlat = isFlat\n        if self.expansion == nil && !isFlat && Plavno.isCustomTransition {\n            self.plavnoStyle = Plavno.style\n        }\n'),
('        self.updateProgress(0.0, transition: .immediate, completion: {})\n        // The bars take','''        if self.plavnoStyle == .rotate {
            // Повёрнутый экран не должен пересекаться с тем, что лежит под ним.
            self.bottomNode.layer.zPosition = -3000.0
            self.dimNode.layer.zPosition = -2900.0
            self.shadowNode.layer.zPosition = -2800.0
        }
        self.updateProgress(0.0, transition: .immediate, completion: {})
        // The bars take'''),
('''        let owner = self.keyframeOwner
        let remove = {
            NavigationTransitionCoordinator.removeProgressKeyframes(from: layers, owner: owner)
''','''        let owner = self.keyframeOwner
        let resetsPose = self.plavnoStyle != nil
        let remove = {
            NavigationTransitionCoordinator.removeProgressKeyframes(from: layers, owner: owner)
            if resetsPose {
                NavigationTransitionCoordinator.resetPlavnoPose(layers: layers)
            }
'''),
('progressKeyPaths = ["position", "bounds", "opacity"]','progressKeyPaths = ["position", "bounds", "opacity", "transform"]'),
('    private func removeOwnedProgressKeyframes() {','''    private static func resetPlavnoPose(layers: [CALayer]) {
        for layer in layers {
            layer.transform = CATransform3DIdentity
            layer.zPosition = 0.0
        }
        // Первые два слоя — экраны; тень и затемнение после перехода не нужны.
        for layer in layers.prefix(2) {
            layer.opacity = 1.0
        }
    }

    private func removeOwnedProgressKeyframes() {'''),
('        var dimInset: CGFloat = 0.0\n','''        if let style = self.plavnoStyle {
            let size = self.container.bounds.size
            let pose = Plavno.pose(style: style, position: position, size: size)
            let visible = 1.0 - max(0.0, min(1.0, position))
            return NavigationTransitionScreenLayout(
                topFrame: CGRect(origin: CGPoint(x: floorToScreenPixels(pose.topOffset.x), y: floorToScreenPixels(pose.topOffset.y)), size: size),
                bottomFrame: CGRect(origin: pose.bottomOffset, size: size),
                dimFrame: CGRect(origin: CGPoint(), size: size),
                dimAlpha: visible * (style == .slide ? 0.1 : 0.25),
                fraction: visible,
                pose: pose
            )
        }
        
        var dimInset: CGFloat = 0.0
'''),
('''        if self.expansion != nil {
            // An expansion's screens stay''','''        if let pose = layout.pose {
            let transform = pose.topTransform(width: layout.topFrame.width)
            self.topNode.layer.transform = transform
            self.shadowNode.layer.transform = transform
            self.bottomNode.layer.transform = pose.bottomTransform
            self.topNode.layer.opacity = Float(pose.topAlpha)
            self.shadowNode.layer.opacity = Float(pose.topAlpha)
            self.updateStill(node: self.bottomNode, frame: layout.bottomFrame, transition: transition)
            self.updateStill(node: self.topNode, frame: layout.topFrame, transition: transition, completion: topCompletion)
        } else if self.expansion != nil {
            // An expansion's screens stay'''),
('        transition.updateFrame(node: self.shadowNode, frame: layout.topFrame)\n','''        if layout.pose != nil {
            self.updateStill(node: self.shadowNode, frame: layout.topFrame, transition: transition)
        } else {
            transition.updateFrame(node: self.shadowNode, frame: layout.topFrame)
        }
'''),
('        if self.expansion == nil {\n            transition.updateFrame(node: self.bottomNode','        if self.expansion == nil && layout.pose == nil {\n            transition.updateFrame(node: self.bottomNode'),
('        let clock = self.clock\n        let timeline =','''        if self.plavnoStyle != nil {
            // Кадры считаются заранее и проигрываются системой: загруженный основной поток не вызывает рывков.
            let poses = layouts.map { $0.pose ?? PlavnoPose() }
            let topTransforms = poses.map { NSValue(caTransform3D: $0.topTransform(width: final.topFrame.width)) }
            let topAlphas = poses.map { NSNumber(value: Float($0.topAlpha)) }
            add(self.topNode.layer, "transform", topTransforms)
            add(self.shadowNode.layer, "transform", topTransforms)
            add(self.bottomNode.layer, "transform", poses.map { NSValue(caTransform3D: $0.bottomTransform) })
            add(self.topNode.layer, "opacity", topAlphas)
            add(self.shadowNode.layer, "opacity", topAlphas)
        }
        let clock = self.clock
        let timeline ='''),
('                spring = .noninteractive\n','                spring = self.plavnoStyle != nil ? Plavno.transitionSpring : NavigationTransitionSpring(dampingRatio: 1.0, response: Plavno.springResponse(0.3))\n'),
('spring: .interactive, velocity: velocity / max','spring: NavigationTransitionSpring(dampingRatio: 0.85, response: Plavno.springResponse(0.3)), velocity: velocity / max'),
('target: 0.0, spring: .noninteractive, overshoots: false','target: 0.0, spring: NavigationTransitionSpring(dampingRatio: 1.0, response: Plavno.springResponse(0.3)), overshoots: false'),
('    private func restoreTopNodeCorners() {\n','''    private func restoreTopNodeCorners() {
        if self.plavnoStyle != nil {
            NavigationTransitionCoordinator.resetPlavnoPose(layers: self.progressLayers)
        }
'''),
)
U='submodules/UIKitRuntimeUtils/Source/UIKitRuntimeUtils/'
ed(U+'UIKitUtils.h',('double animationDurationFactorImpl();\n','double animationDurationFactorImpl();\nvoid setAnimationDurationFactorImpl(double value);\n'))
ed(U+'UIKitUtils.m',('double animationDurationFactorImpl() {\n','''// Plavno: общий множитель длительности. Значение читают и фоновые потоки, поэтому оно атомарное.
static _Atomic double plavnoDurationFactor = 1.0;

static void loadPlavnoDurationFactor() {
    static dispatch_once_t onceToken;
    dispatch_once(&onceToken, ^{
        id value = [[NSUserDefaults standardUserDefaults] objectForKey:@"plavno_duration_factor"];
        if ([value isKindOfClass:[NSNumber class]]) {
            double factor = [value doubleValue];
            if (factor >= 0.4 && factor <= 2.0) {
                plavnoDurationFactor = factor;
            }
        }
    });
}

void setAnimationDurationFactorImpl(double value) {
    loadPlavnoDurationFactor();
    plavnoDurationFactor = value;
}

double animationDurationFactorImpl() {
    loadPlavnoDurationFactor();
'''),('    return (double)UIAnimationDragCoefficient();\n#endif   \n    return 1.0f;','    return (double)UIAnimationDragCoefficient() * plavnoDurationFactor;\n#endif   \n    return plavnoDurationFactor;'))
ed('submodules/BuildConfig/Sources/BuildConfig.m',('        _apiHash = @(APP_CONFIG_API_HASH);\n','''        _apiHash = @(APP_CONFIG_API_HASH);
        // Plavno: ключ вводит владелец телефона, в сборке его нет.
        NSInteger plavnoApiId = [[NSUserDefaults standardUserDefaults] integerForKey:@"plavno_api_id"];
        NSString *plavnoApiHash = [[NSUserDefaults standardUserDefaults] stringForKey:@"plavno_api_hash"];
        if (plavnoApiId > 0 && plavnoApiId <= INT32_MAX && plavnoApiHash.length == 32) {
            _apiId = (int32_t)plavnoApiId;
            _apiHash = plavnoApiHash;
        }
'''))
ed('submodules/PasscodeCore/Sources/Passcode.swift',('        query[kSecAttrAccessGroup as String] = try account','''        // Plavno: подпись бесплатным Apple ID может не дать группу приложений; тогда ключи лежат в связке самого приложения.
        let hasGroup = try FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: self.environment.sharedAccessGroup()) != nil
        guard hasGroup || account.hasPrefix("biometric.") else {
            return query
        }
        query[kSecAttrAccessGroup as String] = try account'''))
A='submodules/TelegramUI/Sources/AppDelegate.swift'
ed(A,
('        configuration.sharedContainerIdentifier = appGroupName\n','        if FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName) != nil {\n            configuration.sharedContainerIdentifier = appGroupName\n        }\n'),
('        let maybeAppGroupUrl = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName)\n','''        var maybeAppGroupUrl = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName)
        if maybeAppGroupUrl == nil, let supportUrl = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first {
            // Plavno: без группы приложений данные хранятся в папке самого приложения. Расширений в сборке нет, делить их не с кем.
            let localUrl = supportUrl.appendingPathComponent("plavno-data", isDirectory: true)
            try? FileManager.default.createDirectory(at: localUrl, withIntermediateDirectories: true, attributes: nil)
            maybeAppGroupUrl = localUrl
        }
'''),
('        self.mainWindow = Window1(hostView: hostView, statusBarHost: statusBarHost)\n','''        self.mainWindow = Window1(hostView: hostView, statusBarHost: statusBarHost)
        Plavno.presentNative = { [weak self] controller in
            self?.mainWindow?.presentNative(controller)
        }
'''),
('                return icons\n            } else {','                // Plavno: значки Telegram чужому клиенту использовать нельзя.\n                icons.removeAll()\n                return icons\n            } else {'),
)
ed('submodules/AuthorizationUI/Sources/AuthorizationSequenceSplashController.swift',('    private func activateLocalization(_ code: String) {\n','''    private func activateLocalization(_ code: String) {
        if !Plavno.hasApiKey {
            let show: (UIViewController) -> Void = { controller in
                Plavno.presentNative?(controller)
            }
            show(Plavno.apiKeyAlert(withSettings: true, present: show))
            return
        }
'''))
AV='submodules/AvatarNode/Sources/'
ell='context.addEllipse(in: CGRect(x: 0.0, y: 0.0, width: bounds.size.width, height:\n%sbounds.size.height))'
ed(AV+'AvatarNode.swift',
(ell%'                ','context.addPath(Plavno.avatarPath(in: CGRect(x: 0.0, y: 0.0, width: bounds.size.width, height: bounds.size.height)))'),
(ell%'            ','context.addPath(Plavno.avatarPath(in: CGRect(x: 0.0, y: 0.0, width: bounds.size.width, height: bounds.size.height)))'),
('self.imageNode.cornerRadius = displayDimensions.height * 0.5\n','self.imageNode.cornerRadius = displayDimensions.height * Plavno.avatarFraction\n'),
('isRoundedRect: self.contentNode.clipStyle == .roundedRect ||','isRoundedRect: self.contentNode.clipStyle == .roundedRect || (self.contentNode.clipStyle == .round && Plavno.avatarFraction < 0.4) ||'))
rr='CGRect(origin: CGPoint(), size: displayDimensions).insetBy(dx: inset, dy: inset)'
ed(AV+'PeerAvatar.swift',
('    context.fillEllipse(in: CGRect(origin: CGPoint(), size: CGSize(width: diameter, height: diameter)))','    context.addPath(Plavno.avatarPath(in: CGRect(origin: CGPoint(), size: CGSize(width: diameter, height: diameter))))\n    context.fillPath()'),
(f'context.addEllipse(in: {rr})',f'context.addPath(Plavno.avatarPath(in: {rr}))'),
(f'context.fillEllipse(in: {rr})',f'context.addPath(Plavno.avatarPath(in: {rr}))\n                            context.fillPath()',3),
('context.addEllipse(in: CGRect(x: 0.0, y: 0.0, width: size.width, height:\n            size.height))','context.addPath(Plavno.avatarPath(in: CGRect(x: 0.0, y: 0.0, width: size.width, height: size.height)))'))
S='submodules/TelegramUI/Components/Chat/ChatMessageDateAndStatusNode/Sources/StringForMessageTimestampStatus.swift'
ed(S,('import Foundation\n','import Foundation\nimport Display\n'),('var dateText = stringForMessageTimestamp(timestamp: timestamp, dateTimeFormat: dateTimeFormat)','var dateText = stringForMessageTimestamp(timestamp: timestamp, dateTimeFormat: dateTimeFormat, withSeconds: Plavno.showSeconds)'))
P='submodules/TelegramUI/Components/PeerInfo/'
ed(P+'PeerInfoScreen/Sources/PeerInfoSettingsItems.swift',('    items[.advanced]!.append(PeerInfoScreenDisclosureItem(id: 6,','''    items[.advanced]!.append(PeerInfoScreenDisclosureItem(id: 1000, text: "Plavno", icon: PresentationResourcesSettings.powerSaving, action: {
        Plavno.openSettings()
    }))
    items[.advanced]!.append(PeerInfoScreenDisclosureItem(id: 6,'''))
ed(P+'ProfileScreen/Sources/Settings/SettingsActions.swift',('    case powerSaving\n','    case powerSaving\n    case plavno\n'),('        case .powerSaving:\n','        case .plavno:\n            Plavno.openSettings()\n        case .powerSaving:\n'))
ed(P+'ProfileScreen/Sources/Settings/SettingsRowViews.swift',('                case let .powerSaving(isOn):\n','                case let .powerSaving(isOn):\n                    cardRows.append(disclosure("plavno", icon: PresentationResourcesSettings.powerSaving, title: "Plavno", destination: .plavno))\n'))
B=files.get('Telegram/BUILD') or open(R+'Telegram/BUILD',encoding='utf-8',newline='').read()
B2=re.sub(r'alternate_icon_folders = \[\n.*?\n\]','alternate_icon_folders = []',B,count=1,flags=re.S); assert B2!=B
files['Telegram/BUILD']=B2
ed('Telegram/BUILD',('    name = "disableExtensions",\n    build_setting_default = False','    name = "disableExtensions",\n    build_setting_default = True'),
('<key>CFBundleDisplayName</key>\n    <string>Telegram</string>','<key>CFBundleDisplayName</key>\n    <string>Plavno</string>',2),
('<key>CFBundleName</key>\n    <string>Telegram</string>','<key>CFBundleName</key>\n    <string>Plavno</string>',B2.count('<key>CFBundleName</key>\n    <string>Telegram</string>')))
ed('build-system/Make/Make.py',("                # Generate DSYM files when building.\n                '--apple_generate_dsym',\n\n                # Require DSYM files as build output.\n                '--output_groups=+dsyms',\n",''))
ed('Telegram/Telegram-iOS/en.lproj/Localizable.strings',('"Tour.Title1" = "Telegram";','"Tour.Title1" = "Plavno";'),('"Tour.Text1" = "The world\'s **fastest** messaging app.\\nIt is **free** and **secure**.";','"Tour.Text1" = "Неофициальный клиент\\nна открытом коде **Telegram**.";'))
for p,s in files.items(): open(R+p,'w',encoding='utf-8',newline='').write(s)
print('ok',len(files))
