import AVFoundation

/// Sunetele și muzica fermei. Categoria „ambient” respectă modul silențios și lasă muzica altor aplicații să meargă.
@MainActor final class SoundBox {
    private let engine = AVAudioEngine(), song = AVAudioPlayerNode(); private var voices: [AVAudioPlayerNode] = [], next = 0
    private var buffers: [String: AVAudioPCMBuffer] = [:], last: [String: Double] = [:], playing: String?, wired = false, running = false, over = false, watchers: [NSObjectProtocol] = []
    var effects = true
    var music = true { didSet { if oldValue != music { refresh() } } }
    private func load(_ n: String) -> AVAudioPCMBuffer? {
        if let b = buffers[n] { return b }
        guard let u = Bundle.module.url(forResource: n, withExtension: "wav", subdirectory: "Sunete"), let f = try? AVAudioFile(forReading: u), let b = AVAudioPCMBuffer(pcmFormat: f.processingFormat, frameCapacity: AVAudioFrameCount(f.length)), (try? f.read(into: b)) != nil else { return nil }
        buffers[n] = b; return b
    }
    func start() {
        guard !over, !running, effects || music, let probe = load("atinge") else { return }
        if !wired {
            wired = true; for _ in 0..<8 { let v = AVAudioPlayerNode(); engine.attach(v); engine.connect(v, to: engine.mainMixerNode, format: probe.format); voices.append(v) }
            engine.attach(song); engine.connect(song, to: engine.mainMixerNode, format: load("muzica_zi")?.format ?? probe.format)
            let c = NotificationCenter.default
            watchers = [c.addObserver(forName: .AVAudioEngineConfigurationChange, object: engine, queue: .main) { [weak self] _ in Task { @MainActor in self?.again() } },
                        c.addObserver(forName: AVAudioSession.interruptionNotification, object: nil, queue: .main) { [weak self] n in let ended = (n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt) == AVAudioSession.InterruptionType.ended.rawValue; Task { @MainActor in if ended { self?.again() } else { self?.running = false } } }]
        }
        try? AVAudioSession.sharedInstance().setCategory(.ambient, mode: .default); try? AVAudioSession.sharedInstance().setActive(true)
        guard (try? engine.start()) != nil else { return }; running = true; voices.forEach { $0.play() }; playing = nil; refresh()
    }
    private func again() { running = false; start() }
    func pause() { guard running else { return }; running = false; song.stop(); playing = nil; engine.pause() }
    /// Oprire completă la ieșirea din joc. O repornire cerută de sistem chiar atunci nu mai are efect.
    func stop() { over = true; running = false; playing = nil; song.stop(); voices.forEach { $0.stop() }; engine.stop(); watchers.forEach(NotificationCenter.default.removeObserver); watchers = []; buffers = [:]; try? AVAudioSession.sharedInstance().setActive(false, options: .notifyOthersOnDeactivation) }
    /// Același sunet cu `k` semitonuri de pentatonică mai sus, calculat o singură dată.
    private func raised(_ n: String, _ k: Int) -> AVAudioPCMBuffer? {
        guard k > 0 else { return load(n) }; let id = "\(n)#\(k)"; if let b = buffers[id] { return b }; guard let a = load(n), let src = a.floatChannelData?[0] else { return load(n) }
        let r = pow(2, Double([0, 2, 4, 7, 9, 12, 14, 16, 19, 21][min(9, k)]) / 12), m = Int(Double(a.frameLength) / r) - 1; guard m > 0, let b = AVAudioPCMBuffer(pcmFormat: a.format, frameCapacity: AVAudioFrameCount(m)), let dst = b.floatChannelData?[0] else { return a }
        b.frameLength = AVAudioFrameCount(m); for i in 0..<m { let x = Double(i) * r, j = Int(x), f = Float(x - Double(j)); dst[i] = src[j] * (1 - f) + src[min(j + 1, Int(a.frameLength) - 1)] * f }; buffers[id] = b; return b
    }
    func play(_ n: String, _ volume: Float = 0.8, tone: Int = 0) {
        guard running, effects, engine.isRunning, let b = raised(n, tone) else { return }
        let t = ProcessInfo.processInfo.systemUptime; if t - (last[n] ?? 0) < 0.06 { return }; last[n] = t
        let v = voices[next]; next = (next + 1) % voices.count; v.volume = volume; v.scheduleBuffer(b, at: nil, options: .interrupts); if !v.isPlaying { v.play() }
    }
    /// Muzica se schimbă după ora din zi.
    func refresh(hour: Int = Calendar.current.component(.hour, from: Date())) {
        guard running, engine.isRunning else { return }; let want = music ? (hour >= 7 && hour < 19 ? "muzica_zi" : "muzica_seara") : nil
        guard want != playing else { return }; song.stop(); playing = want; guard let want, let b = load(want) else { return }
        song.volume = 0.32; song.scheduleBuffer(b, at: nil, options: .loops); song.play()
    }
}
