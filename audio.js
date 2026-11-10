/**
 * Toddler WonderLand - Audio & Speech Engine
 * Uses Web Audio API for zero-dependency, instant, offline sound effects
 * Uses Web Speech API for cheerful spoken words and toddler encouragement
 */

class ToddlerAudioEngine {
    constructor() {
        this.ctx = null;
        this.muted = false;
        this.voiceEnabled = false; // Human computer speech OFF by default so pure real sounds play!
        this.speechVoice = null;
        this.initAudioContext();
        this.initVoices();
        this.initAnimalAudioFiles();
    }

    initAnimalAudioFiles() {
        // Authentic, real original animal recordings
        this.animalAudios = {
            'dog': new Audio('sounds/dog.wav'),
            'cat': new Audio('sounds/cat.wav'),
            'cow': new Audio('sounds/cow.wav'),
            'duck': new Audio('sounds/duck.wav'),
            'lion': new Audio('sounds/lion.wav'),
            'sheep': new Audio('sounds/sheep.wav'),
            'frog': new Audio('sounds/frog.wav'),
            'elephant': new Audio('sounds/elephant.wav')
        };

        // Preload all real animal sounds
        Object.values(this.animalAudios).forEach(audio => {
            audio.preload = 'auto';
        });
    }

    initAudioContext() {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (AudioContext) {
            this.ctx = new AudioContext();
        }
    }

    // Ensure audio context is running (browsers require user gesture)
    resume() {
        if (this.ctx && this.ctx.state === 'suspended') {
            this.ctx.resume();
        }
    }

    initVoices() {
        if (!('speechSynthesis' in window)) return;
        
        const loadVoices = () => {
            const voices = window.speechSynthesis.getVoices();
            // Prefer cheerful, female or child-friendly English voices if available
            this.speechVoice = voices.find(v => 
                (v.lang.startsWith('en') && (v.name.includes('Natural') || v.name.includes('Google') || v.name.includes('Samantha') || v.name.includes('Zira') || v.name.includes('Victoria')))
            ) || voices.find(v => v.lang.startsWith('en')) || voices[0];
        };

        loadVoices();
        if (window.speechSynthesis.onvoiceschanged !== undefined) {
            window.speechSynthesis.onvoiceschanged = loadVoices;
        }
    }

    speak(text, pitch = 1.25, rate = 0.95) {
        if (this.muted || !this.voiceEnabled || !('speechSynthesis' in window)) return;
        
        // Cancel ongoing speech to stay responsive for toddler taps
        window.speechSynthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        if (this.speechVoice) {
            utterance.voice = this.speechVoice;
        }
        utterance.pitch = pitch; // higher pitch sounds warmer and more cheerful for toddlers
        utterance.rate = rate;   // slightly slower, clear articulation
        utterance.volume = 1.0;
        
        window.speechSynthesis.speak(utterance);
    }

    // Bubble Pop Sound
    playPop() {
        if (this.muted || !this.ctx) return;
        this.resume();

        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();

        osc.type = 'sine';
        // Pitch drop creates the classic "pop" suction sound
        osc.frequency.setValueAtTime(450 + Math.random() * 200, now);
        osc.frequency.exponentialRampToValueAtTime(80, now + 0.12);

        gain.gain.setValueAtTime(0.4, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);

        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.start(now);
        osc.stop(now + 0.12);
    }

    // Xylophone / Musical Note Sound
    playNote(freq) {
        if (this.muted || !this.ctx) return;
        this.resume();

        const now = this.ctx.currentTime;

        // Primary bell tone
        const osc1 = this.ctx.createOscillator();
        const gain1 = this.ctx.createGain();
        osc1.type = 'sine';
        osc1.frequency.setValueAtTime(freq, now);

        // Harmonic overtone for woody xylophone character
        const osc2 = this.ctx.createOscillator();
        const gain2 = this.ctx.createGain();
        osc2.type = 'triangle';
        osc2.frequency.setValueAtTime(freq * 3, now);

        gain1.gain.setValueAtTime(0.45, now);
        gain1.gain.exponentialRampToValueAtTime(0.001, now + 0.8);

        gain2.gain.setValueAtTime(0.15, now);
        gain2.gain.exponentialRampToValueAtTime(0.001, now + 0.3);

        osc1.connect(gain1);
        osc2.connect(gain2);
        gain1.connect(this.ctx.destination);
        gain2.connect(this.ctx.destination);

        osc1.start(now);
        osc2.start(now);
        osc1.stop(now + 0.8);
        osc2.stop(now + 0.8);
    }

    // Sparkle / Magic Chime
    playSparkle() {
        if (this.muted || !this.ctx) return;
        this.resume();

        const notes = [523.25, 659.25, 783.99, 1046.50]; // C5, E5, G5, C6 arpeggio
        notes.forEach((freq, idx) => {
            const now = this.ctx.currentTime + (idx * 0.05);
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();

            osc.type = 'triangle';
            osc.frequency.setValueAtTime(freq, now);

            gain.gain.setValueAtTime(0.2, now);
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.4);

            osc.connect(gain);
            gain.connect(this.ctx.destination);

            osc.start(now);
            osc.stop(now + 0.4);
        });
    }

    // Boing / Spring sound (for peekaboo and surprises)
    playBoing() {
        if (this.muted || !this.ctx) return;
        this.resume();

        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();

        osc.type = 'sine';
        osc.frequency.setValueAtTime(150, now);
        osc.frequency.exponentialRampToValueAtTime(600, now + 0.25);
        osc.frequency.exponentialRampToValueAtTime(300, now + 0.4);

        gain.gain.setValueAtTime(0.35, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.45);

        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.start(now);
        osc.stop(now + 0.45);
    }

    // Cheerful Celebratory Fanfare (when completing a row or bursting stars)
    playFanfare() {
        if (this.muted || !this.ctx) return;
        this.resume();

        const chord = [261.63, 329.63, 392.00, 523.25, 659.25]; // C major 7
        chord.forEach((freq, idx) => {
            const now = this.ctx.currentTime + (idx * 0.04);
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();

            osc.type = 'triangle';
            osc.frequency.setValueAtTime(freq, now);

            gain.gain.setValueAtTime(0.2, now);
            gain.gain.exponentialRampToValueAtTime(0.001, now + 1.2);

            osc.connect(gain);
            gain.connect(this.ctx.destination);

            osc.start(now);
            osc.stop(now + 1.2);
        });
    }

    // Toddler Cheering / Applause (clapping bursts + rising happy chimes)
    playApplause() {
        if (this.muted || !this.ctx) return;
        this.resume();

        // 1. Clapping rhythm bursts
        for (let i = 0; i < 8; i++) {
            const clapTime = this.ctx.currentTime + (i * 0.12) + (Math.random() * 0.03);
            
            // Filtered noise buffer for clapping sound
            const bufferSize = this.ctx.sampleRate * 0.06;
            const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
            const data = buffer.getChannelData(0);
            for (let j = 0; j < bufferSize; j++) {
                data[j] = Math.random() * 2 - 1;
            }

            const noise = this.ctx.createBufferSource();
            noise.buffer = buffer;

            const filter = this.ctx.createBiquadFilter();
            filter.type = 'bandpass';
            filter.frequency.setValueAtTime(1200 + (Math.random() * 400), clapTime);
            filter.Q.setValueAtTime(2.5, clapTime);

            const gain = this.ctx.createGain();
            gain.gain.setValueAtTime(0.3, clapTime);
            gain.gain.exponentialRampToValueAtTime(0.001, clapTime + 0.06);

            noise.connect(filter);
            filter.connect(gain);
            gain.connect(this.ctx.destination);

            noise.start(clapTime);
        }

        // 2. Cheerful victory chimes
        [523.25, 659.25, 783.99, 1046.50, 1318.51].forEach((freq, idx) => {
            const chimeTime = this.ctx.currentTime + 0.3 + (idx * 0.08);
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();

            osc.type = 'sine';
            osc.frequency.setValueAtTime(freq, chimeTime);

            gain.gain.setValueAtTime(0.22, chimeTime);
            gain.gain.exponentialRampToValueAtTime(0.001, chimeTime + 0.7);

            osc.connect(gain);
            gain.connect(this.ctx.destination);

            osc.start(chimeTime);
            osc.stop(chimeTime + 0.7);
        });
    }

    // Play Authentic Real Animal Sound Recordings
    playAnimalSound(type) {
        if (this.muted) return;
        this.resume();

        const audio = this.animalAudios ? this.animalAudios[type] : null;
        if (audio) {
            try {
                audio.currentTime = 0;
                const p = audio.play();
                if (p !== undefined) {
                    p.catch(err => {
                        console.warn('Playing fallback synth for', type, err);
                        this.playSynthesizedAnimal(type);
                    });
                }
                return;
            } catch (e) {
                this.playSynthesizedAnimal(type);
                return;
            }
        }

        this.playSynthesizedAnimal(type);
    }

    // Synthesized Sound Effects Fallback
    playSynthesizedAnimal(type) {
        if (this.muted || !this.ctx) return;
        this.resume();

        const now = this.ctx.currentTime;

        switch (type) {
            case 'dog': {
                // Playful double bark
                [0, 0.16].forEach(offset => {
                    const osc = this.ctx.createOscillator();
                    const gain = this.ctx.createGain();
                    osc.type = 'sawtooth';
                    osc.frequency.setValueAtTime(220, now + offset);
                    osc.frequency.exponentialRampToValueAtTime(110, now + offset + 0.12);

                    gain.gain.setValueAtTime(0.35, now + offset);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.12);

                    osc.connect(gain);
                    gain.connect(this.ctx.destination);
                    osc.start(now + offset);
                    osc.stop(now + offset + 0.13);
                });
                break;
            }
            case 'cat': {
                // Gentle "Meow" glide
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'sine';
                osc.frequency.setValueAtTime(380, now);
                osc.frequency.exponentialRampToValueAtTime(580, now + 0.25);
                osc.frequency.exponentialRampToValueAtTime(320, now + 0.55);

                gain.gain.setValueAtTime(0.3, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.6);

                osc.connect(gain);
                gain.connect(this.ctx.destination);
                osc.start(now);
                osc.stop(now + 0.6);
                break;
            }
            case 'cow': {
                // Deep "Mooo"
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(110, now);
                osc.frequency.linearRampToValueAtTime(140, now + 0.3);
                osc.frequency.exponentialRampToValueAtTime(95, now + 0.8);

                gain.gain.setValueAtTime(0.4, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.85);

                osc.connect(gain);
                gain.connect(this.ctx.destination);
                osc.start(now);
                osc.stop(now + 0.85);
                break;
            }
            case 'duck': {
                // "Quack Quack"
                [0, 0.18].forEach(offset => {
                    const osc = this.ctx.createOscillator();
                    const gain = this.ctx.createGain();
                    osc.type = 'sawtooth';
                    osc.frequency.setValueAtTime(300, now + offset);
                    osc.frequency.exponentialRampToValueAtTime(180, now + offset + 0.14);

                    gain.gain.setValueAtTime(0.28, now + offset);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.14);

                    osc.connect(gain);
                    gain.connect(this.ctx.destination);
                    osc.start(now + offset);
                    osc.stop(now + offset + 0.15);
                });
                break;
            }
            case 'sheep': {
                // "Baa-aa" with vibrato
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(190, now);

                // LFO vibrato
                const lfo = this.ctx.createOscillator();
                const lfoGain = this.ctx.createGain();
                lfo.frequency.setValueAtTime(8, now); // 8 Hz vibrato
                lfoGain.gain.setValueAtTime(15, now);

                lfo.connect(osc.frequency);
                gain.gain.setValueAtTime(0.35, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.65);

                osc.connect(gain);
                gain.connect(this.ctx.destination);

                lfo.start(now);
                osc.start(now);
                lfo.stop(now + 0.65);
                osc.stop(now + 0.65);
                break;
            }
            case 'frog': {
                // Ribbit croak
                [0, 0.15].forEach(offset => {
                    const osc = this.ctx.createOscillator();
                    const gain = this.ctx.createGain();
                    osc.type = 'sawtooth';
                    osc.frequency.setValueAtTime(140, now + offset);
                    osc.frequency.linearRampToValueAtTime(190, now + offset + 0.08);

                    gain.gain.setValueAtTime(0.3, now + offset);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.1);

                    osc.connect(gain);
                    gain.connect(this.ctx.destination);
                    osc.start(now + offset);
                    osc.stop(now + offset + 0.11);
                });
                break;
            }
            case 'lion': {
                // Warm friendly growl / roar
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'sawtooth';
                osc.frequency.setValueAtTime(90, now);
                osc.frequency.linearRampToValueAtTime(130, now + 0.3);
                osc.frequency.exponentialRampToValueAtTime(70, now + 0.7);

                gain.gain.setValueAtTime(0.35, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.75);

                osc.connect(gain);
                gain.connect(this.ctx.destination);
                osc.start(now);
                osc.stop(now + 0.75);
                break;
            }
            case 'elephant': {
                // Trumpet sound
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'sawtooth';
                osc.frequency.setValueAtTime(320, now);
                osc.frequency.linearRampToValueAtTime(480, now + 0.2);
                osc.frequency.linearRampToValueAtTime(420, now + 0.5);

                gain.gain.setValueAtTime(0.3, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.6);

                osc.connect(gain);
                gain.connect(this.ctx.destination);
                osc.start(now);
                osc.stop(now + 0.6);
                break;
            }
            default:
                this.playSparkle();
        }
    }

    // Vehicle Sound Effects
    playVehicleSound(type) {
        if (this.muted || !this.ctx) return;
        this.resume();

        const now = this.ctx.currentTime;

        switch (type) {
            case 'car': {
                // Beep Beep!
                [0, 0.15].forEach(offset => {
                    const osc = this.ctx.createOscillator();
                    const gain = this.ctx.createGain();
                    osc.type = 'sine';
                    osc.frequency.setValueAtTime(440, now + offset);

                    gain.gain.setValueAtTime(0.35, now + offset);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.1);

                    osc.connect(gain);
                    gain.connect(this.ctx.destination);
                    osc.start(now + offset);
                    osc.stop(now + offset + 0.1);
                });
                break;
            }
            case 'train': {
                // Choo Choo! Dual horn
                [0, 0.22].forEach(offset => {
                    [330, 440].forEach(f => {
                        const osc = this.ctx.createOscillator();
                        const gain = this.ctx.createGain();
                        osc.type = 'triangle';
                        osc.frequency.setValueAtTime(f, now + offset);

                        gain.gain.setValueAtTime(0.25, now + offset);
                        gain.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.18);

                        osc.connect(gain);
                        gain.connect(this.ctx.destination);
                        osc.start(now + offset);
                        osc.stop(now + offset + 0.18);
                    });
                });
                break;
            }
            case 'fire-truck': {
                // Wee-Woo Siren
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'sawtooth';
                osc.frequency.setValueAtTime(650, now);
                osc.frequency.linearRampToValueAtTime(850, now + 0.25);
                osc.frequency.linearRampToValueAtTime(650, now + 0.5);
                osc.frequency.linearRampToValueAtTime(850, now + 0.75);

                gain.gain.setValueAtTime(0.25, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.8);

                osc.connect(gain);
                gain.connect(this.ctx.destination);
                osc.start(now);
                osc.stop(now + 0.8);
                break;
            }
            case 'airplane': {
                // Whoosh jet sound
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'sine';
                osc.frequency.setValueAtTime(200, now);
                osc.frequency.exponentialRampToValueAtTime(600, now + 0.4);
                osc.frequency.exponentialRampToValueAtTime(150, now + 0.8);

                gain.gain.setValueAtTime(0.3, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.85);

                osc.connect(gain);
                gain.connect(this.ctx.destination);
                osc.start(now);
                osc.stop(now + 0.85);
                break;
            }
            case 'boat': {
                // Foghorn toot!
                const osc = this.ctx.createOscillator();
                const gain = this.ctx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(130, now);

                gain.gain.setValueAtTime(0.4, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.7);

                osc.connect(gain);
                gain.connect(this.ctx.destination);
                osc.start(now);
                osc.stop(now + 0.7);
                break;
            }
            case 'bicycle': {
                // Bicycle bell trill "Ring Ring!"
                [0, 0.06, 0.12, 0.22, 0.28, 0.34].forEach(offset => {
                    const osc = this.ctx.createOscillator();
                    const gain = this.ctx.createGain();
                    osc.type = 'sine';
                    osc.frequency.setValueAtTime(1500, now + offset);

                    gain.gain.setValueAtTime(0.18, now + offset);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.05);

                    osc.connect(gain);
                    gain.connect(this.ctx.destination);
                    osc.start(now + offset);
                    osc.stop(now + offset + 0.05);
                });
                break;
            }
            default:
                this.playSparkle();
        }
    }
}

// Global audio singleton
window.toddlerAudio = new ToddlerAudioEngine();
