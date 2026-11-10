/**
 * Toddler WonderLand - Main Application Logic
 * Interactive Learning & Sensory Play for Toddlers (Ages 1 - 4)
 */

document.addEventListener('DOMContentLoaded', () => {
    // Current Active Tab
    let activeTab = 'animals';
    let bubbleAnimationId = null;
    let autoSongTimeout = null;
    let isDrawing = false;
    let popCount = 0;

    // Elements
    const tabButtons = document.querySelectorAll('.nav-tab');
    const sections = document.querySelectorAll('.game-section');
    const particleContainer = document.getElementById('particle-container');
    const fullscreenBtn = document.getElementById('fullscreen-btn');
    const audioToggleBtn = document.getElementById('audio-toggle-btn');
    const voiceToggleBtn = document.getElementById('voice-toggle-btn');
    const parentLockBtn = document.getElementById('parent-lock-btn');
    const parentModal = document.getElementById('parent-modal');
    const closeParentModalBtn = document.getElementById('close-parent-modal');
    const voiceToggleInput = document.getElementById('voice-toggle');
    const sfxToggleInput = document.getElementById('sfx-toggle');

    // --- NAVIGATION TABS ---
    tabButtons.forEach(btn => {
        btn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            const target = btn.dataset.tab;
            switchTab(target);
            triggerHaptic();
            window.toddlerAudio.playPop();
        });
    });

    function switchTab(tabId) {
        if (activeTab === tabId) return;

        // Stop any running animations/timers from previous tab
        stopBubbleSpawner();
        stopSongPlayback();
        stopSafariActivities();

        activeTab = tabId;

        tabButtons.forEach(b => b.classList.toggle('active', b.dataset.tab === tabId));
        sections.forEach(s => {
            const isActive = s.id === `section-${tabId}`;
            s.classList.toggle('active-section', isActive);
        });

        // Initialize specific section behavior
        if (tabId === 'bubbles') {
            startBubbleSpawner();
            window.toddlerAudio.speak("Let's pop bubbles!");
        } else if (tabId === 'animals') {
            window.toddlerAudio.speak("Tap an animal!");
        } else if (tabId === 'vehicles') {
            window.toddlerAudio.speak("Beep beep! Pick a vehicle!");
        } else if (tabId === 'music') {
            window.toddlerAudio.speak("Make some music!");
        } else if (tabId === 'peekaboo') {
            window.toddlerAudio.speak("Peekaboo! Tap to open!");
        } else if (tabId === 'sparkle') {
            initSparkleCanvas();
            window.toddlerAudio.speak("Magic finger paint!");
        }
    }

    // --- HAPTIC FEEDBACK ---
    function triggerHaptic(duration = 35) {
        if ('vibrate' in navigator) {
            try {
                navigator.vibrate(duration);
            } catch (err) {
                // Ignore vibration errors if blocked by browser policy
            }
        }
    }

    // --- FLOATING SPARKLE / STAR PARTICLES ---
    function createCelebration(x, y, count = 12, emojis = ['⭐', '💖', '✨', '🎈', '🎉']) {
        for (let i = 0; i < count; i++) {
            const el = document.createElement('div');
            el.className = 'floating-particle';
            el.textContent = emojis[Math.floor(Math.random() * emojis.length)];
            
            // Random direction
            const angle = Math.random() * Math.PI * 2;
            const dist = 50 + Math.random() * 100;
            const tx = Math.cos(angle) * dist;
            const ty = Math.sin(angle) * dist - 30; // slight upward drift

            el.style.left = `${x}px`;
            el.style.top = `${y}px`;
            el.style.setProperty('--tx', `${tx}px`);
            el.style.setProperty('--ty', `${ty}px`);
            el.style.fontSize = `${24 + Math.random() * 20}px`;

            particleContainer.appendChild(el);
            setTimeout(() => el.remove(), 1000);
        }
    }

    // ==========================================
    // 1. ANIMAL SAFARI (Free Play, Quiz, & Parade)
    // ==========================================
    const animalCards = document.querySelectorAll('.animal-card');
    const safariFreeBtn = document.getElementById('safari-mode-free');
    const safariQuizBtn = document.getElementById('safari-mode-quiz');
    const safariParadeBtn = document.getElementById('safari-mode-parade');
    const animalPromptPill = document.getElementById('animal-prompt-pill');
    const welcomeSplash = document.getElementById('welcome-splash');
    const startSafariBtn = document.getElementById('start-safari-btn');

    let safariMode = 'free'; // 'free', 'quiz', 'parade'
    let targetAnimalCard = null;
    let quizTimeout = null;
    let quizHintTimeout = null;
    let paradeTimeout = null;
    let paradeIndex = 0;

    // Welcome Splash Screen Dismissal & Audio Activation
    function startAudioAndSafari() {
        if (!welcomeSplash || welcomeSplash.classList.contains('hidden')) return;
        welcomeSplash.classList.add('hidden');

        window.toddlerAudio.resume();
        window.toddlerAudio.playFanfare();
        createCelebration(window.innerWidth / 2, window.innerHeight / 2, 20, ['🦁', '⭐', '🐾', '💖', '✨']);

        setTimeout(() => {
            window.toddlerAudio.speak("Welcome to Animal Safari! Let's explore!");
        }, 400);
    }

    if (welcomeSplash) {
        welcomeSplash.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            startAudioAndSafari();
        });
    }

    if (startSafariBtn) {
        startSafariBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            e.stopPropagation();
            startAudioAndSafari();
        });
    }

    function stopSafariActivities() {
        if (quizTimeout) {
            clearTimeout(quizTimeout);
            quizTimeout = null;
        }
        if (quizHintTimeout) {
            clearTimeout(quizHintTimeout);
            quizHintTimeout = null;
        }
        if (paradeTimeout) {
            clearTimeout(paradeTimeout);
            paradeTimeout = null;
        }
        animalCards.forEach(c => {
            c.classList.remove('target-hint', 'parade-dancing');
        });
    }

    function setSafariMode(mode) {
        safariMode = mode;
        stopSafariActivities();

        if (safariFreeBtn) safariFreeBtn.classList.toggle('active-mode', mode === 'free');
        if (safariQuizBtn) safariQuizBtn.classList.toggle('active-mode', mode === 'quiz');
        if (safariParadeBtn) safariParadeBtn.classList.toggle('active-mode', mode === 'parade');

        triggerHaptic(40);
        window.toddlerAudio.playPop();

        if (mode === 'free') {
            if (animalPromptPill) animalPromptPill.textContent = '🐾 Tap any animal to hear its sound!';
            window.toddlerAudio.speak("Free play! Tap any animal!");
        } else if (mode === 'quiz') {
            startNextAnimalQuiz();
        } else if (mode === 'parade') {
            startSafariParade();
        }
    }

    if (safariFreeBtn) {
        safariFreeBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            setSafariMode('free');
        });
    }

    if (safariQuizBtn) {
        safariQuizBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            setSafariMode('quiz');
        });
    }

    if (safariParadeBtn) {
        safariParadeBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            setSafariMode('parade');
        });
    }

    // --- "FIND THE ANIMAL" QUIZ MODE ---
    function startNextAnimalQuiz() {
        stopSafariActivities();

        // Pick a random animal different from current target if possible
        const cardsArray = Array.from(animalCards);
        const candidates = cardsArray.filter(c => c !== targetAnimalCard);
        targetAnimalCard = candidates[Math.floor(Math.random() * candidates.length)] || cardsArray[0];

        const targetName = targetAnimalCard.dataset.name;
        const targetSound = targetAnimalCard.dataset.sound;

        if (animalPromptPill) {
            animalPromptPill.textContent = `🔍 Can you find the ${targetName}? ${targetSound}`;
        }

        window.toddlerAudio.playSparkle();
        setTimeout(() => {
            window.toddlerAudio.speak(`Can you find the ${targetName}? ${targetSound}`);
        }, 300);

        // Gentle visual hint after 5 seconds if the toddler hasn't tapped yet
        quizHintTimeout = setTimeout(() => {
            if (safariMode === 'quiz' && targetAnimalCard) {
                targetAnimalCard.classList.add('target-hint');
            }
        }, 5000);
    }

    // --- SAFARI PARADE MODE ---
    function startSafariParade() {
        stopSafariActivities();
        paradeIndex = 0;

        if (animalPromptPill) {
            animalPromptPill.textContent = '🎉 Animal Parade Party! Watch them dance!';
        }

        window.toddlerAudio.speak("Here comes the Animal Parade!");

        function advanceParade() {
            if (safariMode !== 'parade' || activeTab !== 'animals') return;

            // Clear previous dancer
            animalCards.forEach(c => c.classList.remove('parade-dancing'));

            if (paradeIndex >= animalCards.length) {
                // Parade grand finale!
                window.toddlerAudio.playFanfare();
                window.toddlerAudio.playApplause();
                createCelebration(window.innerWidth / 2, window.innerHeight / 2, 25, ['🌟', '🎉', '🏆', '💖', '🐾']);
                if (animalPromptPill) animalPromptPill.textContent = '🌟 Yay! What a wonderful parade!';
                setTimeout(() => {
                    window.toddlerAudio.speak("Hooray! Great job everyone!");
                }, 400);

                // Return to free play after finale
                paradeTimeout = setTimeout(() => {
                    setSafariMode('free');
                }, 3500);
                return;
            }

            const currentCard = animalCards[paradeIndex];
            currentCard.classList.add('parade-dancing');

            const animal = currentCard.dataset.animal;
            const name = currentCard.dataset.name;
            const sound = currentCard.dataset.sound;

            const rect = currentCard.getBoundingClientRect();
            createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 3, 6, ['🎵', '✨', '🐾']);

            window.toddlerAudio.playAnimalSound(animal);
            if (window.toddlerAudio.voiceEnabled) {
                setTimeout(() => {
                    window.toddlerAudio.speak(`${name}!`);
                }, 700);
            }

            paradeIndex++;
            paradeTimeout = setTimeout(advanceParade, 1600);
        }

        paradeTimeout = setTimeout(advanceParade, 800);
    }

    // --- ANIMAL CARD INTERACTIONS ---
    animalCards.forEach(card => {
        card.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            triggerHaptic(50);

            const animal = card.dataset.animal;
            const name = card.dataset.name;
            const sound = card.dataset.sound;

            // Squash & stretch bounce animation
            card.classList.remove('bounce-active');
            void card.offsetWidth; // trigger reflow
            card.classList.add('bounce-active');

            const rect = card.getBoundingClientRect();

            if (safariMode === 'free') {
                createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 3, 8, ['❤️', '⭐', '🐾', '✨']);
                // Play ONLY authentic real animal sound
                window.toddlerAudio.playAnimalSound(animal);

                // Only speak if user specifically turned voice ON
                if (window.toddlerAudio.voiceEnabled) {
                    setTimeout(() => {
                        window.toddlerAudio.speak(`${name}! ${sound}`);
                    }, 800);
                }

            } else if (safariMode === 'quiz') {
                // Remove visual hint
                card.classList.remove('target-hint');
                if (quizHintTimeout) clearTimeout(quizHintTimeout);

                if (card === targetAnimalCard) {
                    // CORRECT ANIMAL!
                    createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 3, 18, ['🌟', '🎉', '💖', '⭐', '🐾']);
                    window.toddlerAudio.playAnimalSound(animal);
                    window.toddlerAudio.playApplause();

                    if (animalPromptPill) {
                        animalPromptPill.textContent = `🌟 Hooray! You found the ${name}! ⭐`;
                    }

                    if (window.toddlerAudio.voiceEnabled) {
                        setTimeout(() => {
                            window.toddlerAudio.speak(`Hooray! You found the ${name}! Great job!`);
                        }, 500);
                    }

                    quizTimeout = setTimeout(() => {
                        if (safariMode === 'quiz') {
                            startNextAnimalQuiz();
                        }
                    }, 2800);

                } else {
                    // WRONG ANIMAL - Gentle positive reinforcement (No failure state)
                    createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 3, 5, ['🐾', '✨']);
                    window.toddlerAudio.playAnimalSound(animal);

                    if (window.toddlerAudio.voiceEnabled) {
                        const targetName = targetAnimalCard ? targetAnimalCard.dataset.name : '';
                        setTimeout(() => {
                            window.toddlerAudio.speak(`That is the ${name}! Can you find the ${targetName}?`);
                        }, 400);
                    }
                }

            } else if (safariMode === 'parade') {
                // If toddler taps during parade, play real animal sound and dance that card
                createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 3, 8, ['🎉', '✨']);
                window.toddlerAudio.playAnimalSound(animal);
                if (window.toddlerAudio.voiceEnabled) {
                    setTimeout(() => {
                        window.toddlerAudio.speak(`${name}! ${sound}`);
                    }, 800);
                }
            }
        });
    });

    // ==========================================
    // 2. BUBBLE / BALLOON POPPING
    // ==========================================
    const bubbleArea = document.getElementById('bubble-area');
    const bubbleCounterDisplay = document.getElementById('bubble-counter');
    const colors = [
        { name: 'Red', hex: '#FF5252', light: '#FF8A80' },
        { name: 'Blue', hex: '#448AFF', light: '#82B1FF' },
        { name: 'Yellow', hex: '#FFD600', light: '#FFFF8D' },
        { name: 'Green', hex: '#00E676', light: '#B9F6CA' },
        { name: 'Purple', hex: '#E040FB', light: '#EA80FC' },
        { name: 'Orange', hex: '#FF9100', light: '#FFD180' },
        { name: 'Pink', hex: '#FF4081', light: '#FF80AB' }
    ];

    let bubbleTimer = null;

    function startBubbleSpawner() {
        stopBubbleSpawner();
        // Spawn initial batch
        for (let i = 0; i < 6; i++) {
            setTimeout(() => spawnBubble(), i * 350);
        }
        // Continuous spawn
        bubbleTimer = setInterval(() => {
            const currentBubbles = bubbleArea.querySelectorAll('.floating-bubble').length;
            if (currentBubbles < 10) {
                spawnBubble();
            }
        }, 800);
    }

    function stopBubbleSpawner() {
        if (bubbleTimer) {
            clearInterval(bubbleTimer);
            bubbleTimer = null;
        }
        bubbleArea.innerHTML = '';
    }

    function spawnBubble() {
        if (activeTab !== 'bubbles') return;

        const bubble = document.createElement('div');
        bubble.className = 'floating-bubble';

        const colorObj = colors[Math.floor(Math.random() * colors.length)];
        const size = Math.floor(80 + Math.random() * 55); // Large easy targets for tiny toddler fingers
        const startX = Math.floor(Math.random() * (bubbleArea.clientWidth - size - 20) + 10);
        const floatDuration = 6 + Math.random() * 4; // Gentle float speed

        bubble.style.width = `${size}px`;
        bubble.style.height = `${size}px`;
        bubble.style.left = `${startX}px`;
        bubble.style.background = `radial-gradient(circle at 30% 30%, ${colorObj.light}, ${colorObj.hex})`;
        bubble.style.boxShadow = `0 10px 25px ${colorObj.hex}66, inset 0 0 15px rgba(255,255,255,0.8)`;
        bubble.style.animationDuration = `${floatDuration}s`;

        // Inner shine highlight
        const shine = document.createElement('div');
        shine.className = 'bubble-shine';
        bubble.appendChild(shine);

        // Surprise emoji inside some bubbles (stars, hearts, smiles)
        if (Math.random() > 0.45) {
            const face = document.createElement('span');
            face.className = 'bubble-icon';
            face.textContent = ['⭐', '💖', '🧸', '🐣', '🌸', '🍎'][Math.floor(Math.random() * 6)];
            bubble.appendChild(face);
        }

        const popHandler = (e) => {
            e.preventDefault();
            e.stopPropagation();
            triggerHaptic(40);

            const rect = bubble.getBoundingClientRect();
            createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 2, 10, ['✨', '🫧', '💫', colorObj.name === 'Red' ? '🍓' : '⭐']);

            window.toddlerAudio.playPop();
            window.toddlerAudio.speak(colorObj.name);

            popCount++;
            if (bubbleCounterDisplay) {
                bubbleCounterDisplay.textContent = `Pops: ${popCount} ⭐`;
            }

            // Milestone fanfare every 7 pops
            if (popCount % 7 === 0) {
                window.toddlerAudio.playFanfare();
                createCelebration(window.innerWidth / 2, window.innerHeight / 2, 25, ['🌟', '🎉', '🏆', '💖']);
                setTimeout(() => window.toddlerAudio.speak("Hooray! Great job!"), 400);
            }

            bubble.remove();
            // Spawn a replacement bubble quickly
            setTimeout(spawnBubble, 200);
        };

        bubble.addEventListener('pointerdown', popHandler);

        // Remove if it floats off top of screen
        bubble.addEventListener('animationend', () => {
            bubble.remove();
            if (activeTab === 'bubbles') {
                spawnBubble();
            }
        });

        bubbleArea.appendChild(bubble);
    }

    // ==========================================
    // 3. VEHICLES ON THE MOVE
    // ==========================================
    const vehicleCards = document.querySelectorAll('.vehicle-card');
    vehicleCards.forEach(card => {
        card.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            triggerHaptic(50);

            const vehicle = card.dataset.vehicle;
            const name = card.dataset.name;
            const sound = card.dataset.sound;

            card.classList.remove('drive-active');
            void card.offsetWidth;
            card.classList.add('drive-active');

            const rect = card.getBoundingClientRect();
            createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 2, 8, ['💨', '✨', '⚡', '🌟']);

            window.toddlerAudio.playVehicleSound(vehicle);

            setTimeout(() => {
                window.toddlerAudio.speak(`${name}! ${sound}`);
            }, 350);
        });
    });

    // ==========================================
    // 4. RAINBOW XYLOPHONE & MUSIC
    // ==========================================
    const xyloKeys = document.querySelectorAll('.xylo-key');
    xyloKeys.forEach(key => {
        const triggerKey = () => {
            triggerHaptic(40);
            const freq = parseFloat(key.dataset.freq);
            const noteName = key.dataset.note;

            key.classList.remove('key-pressed');
            void key.offsetWidth;
            key.classList.add('key-pressed');

            const rect = key.getBoundingClientRect();
            createCelebration(rect.left + rect.width / 2, rect.top, 5, ['🎵', '🎶', '⭐', '✨']);

            window.toddlerAudio.playNote(freq);
        };

        key.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            triggerKey();
        });
    });

    // Nursery Rhyme Songs for Toddlers
    const nurserySongs = {
        twinkle: [
            { note: 'C', duration: 400 }, { note: 'C', duration: 400 },
            { note: 'G', duration: 400 }, { note: 'G', duration: 400 },
            { note: 'A', duration: 400 }, { note: 'A', duration: 400 },
            { note: 'G', duration: 800 },
            { note: 'F', duration: 400 }, { note: 'F', duration: 400 },
            { note: 'E', duration: 400 }, { note: 'E', duration: 400 },
            { note: 'D', duration: 400 }, { note: 'D', duration: 400 },
            { note: 'C', duration: 800 }
        ],
        mary: [
            { note: 'E', duration: 400 }, { note: 'D', duration: 400 },
            { note: 'C', duration: 400 }, { note: 'D', duration: 400 },
            { note: 'E', duration: 400 }, { note: 'E', duration: 400 },
            { note: 'E', duration: 800 },
            { note: 'D', duration: 400 }, { note: 'D', duration: 400 },
            { note: 'D', duration: 800 },
            { note: 'E', duration: 400 }, { note: 'G', duration: 400 },
            { note: 'G', duration: 800 }
        ]
    };

    const songBtns = document.querySelectorAll('.song-btn');
    songBtns.forEach(btn => {
        btn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            triggerHaptic(50);
            stopSongPlayback();

            const songKey = btn.dataset.song;
            const song = nurserySongs[songKey];
            if (!song) return;

            window.toddlerAudio.speak("Listen to the song!");

            let step = 0;
            function playNextNote() {
                if (step >= song.length || activeTab !== 'music') {
                    window.toddlerAudio.playFanfare();
                    return;
                }

                const item = song[step];
                const matchingKey = Array.from(xyloKeys).find(k => k.dataset.note === item.note);
                if (matchingKey) {
                    matchingKey.classList.remove('key-pressed');
                    void matchingKey.offsetWidth;
                    matchingKey.classList.add('key-pressed');

                    const freq = parseFloat(matchingKey.dataset.freq);
                    window.toddlerAudio.playNote(freq);

                    const rect = matchingKey.getBoundingClientRect();
                    createCelebration(rect.left + rect.width / 2, rect.top, 3, ['🎵', '✨']);
                }

                step++;
                autoSongTimeout = setTimeout(playNextNote, item.duration);
            }

            autoSongTimeout = setTimeout(playNextNote, 800);
        });
    });

    function stopSongPlayback() {
        if (autoSongTimeout) {
            clearTimeout(autoSongTimeout);
            autoSongTimeout = null;
        }
    }

    // ==========================================
    // 5. SHAPES & FRUITS PEEKABOO
    // ==========================================
    const peekabooBoxes = document.querySelectorAll('.peekaboo-box');
    peekabooBoxes.forEach(box => {
        box.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            triggerHaptic(50);

            const isOpened = box.classList.contains('opened');
            const name = box.dataset.name;
            const phrase = box.dataset.phrase;

            if (!isOpened) {
                box.classList.add('opened');
                window.toddlerAudio.playBoing();

                const rect = box.getBoundingClientRect();
                createCelebration(rect.left + rect.width / 2, rect.top + rect.height / 2, 10, ['✨', '🎉', '⭐', '🎈']);

                setTimeout(() => {
                    window.toddlerAudio.speak(`${name}! ${phrase}`);
                }, 300);
            } else {
                // Close back for repeated toddler discovery fun
                box.classList.remove('opened');
                window.toddlerAudio.playPop();
            }
        });
    });

    // ==========================================
    // 6. SENSORY SPARKLE FINGER PAINT
    // ==========================================
    const canvas = document.getElementById('sparkle-canvas');
    let ctx = null;
    const sparkleColors = ['#FF1744', '#FF9100', '#FFEA00', '#00E676', '#00E5FF', '#D500F9', '#FF4081'];
    let lastPoint = null;
    let strokeCount = 0;

    function initSparkleCanvas() {
        if (!canvas) return;
        ctx = canvas.getContext('2d');
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);
    }

    function resizeCanvas() {
        if (!canvas) return;
        const rect = canvas.getBoundingClientRect();
        canvas.width = rect.width * window.devicePixelRatio;
        canvas.height = rect.height * window.devicePixelRatio;
        if (ctx) {
            ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
            ctx.lineCap = 'round';
            ctx.lineJoin = 'round';
        }
    }

    function drawSparklePoint(x, y) {
        if (!ctx) return;
        strokeCount++;

        const color = sparkleColors[strokeCount % sparkleColors.length];
        const radius = 18 + Math.sin(strokeCount * 0.2) * 8;

        // Glowing colorful dot
        ctx.save();
        ctx.beginPath();
        ctx.arc(x, y, radius, 0, Math.PI * 2);
        ctx.fillStyle = color;
        ctx.shadowColor = color;
        ctx.shadowBlur = 18;
        ctx.fill();
        ctx.restore();

        // Little star burst on canvas every few points
        if (strokeCount % 6 === 0) {
            window.toddlerAudio.playSparkle();
            triggerHaptic(20);
        }
    }

    if (canvas) {
        const handleStart = (e) => {
            isDrawing = true;
            const rect = canvas.getBoundingClientRect();
            const clientX = e.touches ? e.touches[0].clientX : e.clientX;
            const clientY = e.touches ? e.touches[0].clientY : e.clientY;
            const x = clientX - rect.left;
            const y = clientY - rect.top;
            lastPoint = { x, y };
            drawSparklePoint(x, y);
        };

        const handleMove = (e) => {
            if (!isDrawing) return;
            const rect = canvas.getBoundingClientRect();
            const clientX = e.touches ? e.touches[0].clientX : e.clientX;
            const clientY = e.touches ? e.touches[0].clientY : e.clientY;
            const x = clientX - rect.left;
            const y = clientY - rect.top;

            if (lastPoint) {
                // Interpolate points for buttery smooth lines even during fast toddler swipes
                const dist = Math.hypot(x - lastPoint.x, y - lastPoint.y);
                const steps = Math.max(1, Math.floor(dist / 8));
                for (let i = 1; i <= steps; i++) {
                    const ix = lastPoint.x + (x - lastPoint.x) * (i / steps);
                    const iy = lastPoint.y + (y - lastPoint.y) * (i / steps);
                    drawSparklePoint(ix, iy);
                }
            }
            lastPoint = { x, y };
        };

        const handleEnd = () => {
            isDrawing = false;
            lastPoint = null;
        };

        canvas.addEventListener('pointerdown', handleStart);
        canvas.addEventListener('pointermove', handleMove);
        canvas.addEventListener('pointerup', handleEnd);
        canvas.addEventListener('pointercancel', handleEnd);

        // Clear Canvas Magic Button
        const clearBtn = document.getElementById('clear-canvas-btn');
        if (clearBtn) {
            clearBtn.addEventListener('pointerdown', (e) => {
                e.preventDefault();
                triggerHaptic(60);
                if (ctx && canvas) {
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    createCelebration(window.innerWidth / 2, window.innerHeight / 2, 20, ['🌈', '✨', '🫧', '🎨']);
                    window.toddlerAudio.playFanfare();
                    window.toddlerAudio.speak("Magic clean! Draw again!");
                }
            });
        }
    }

    // ==========================================
    // 7. PARENT CONTROLS & FULLSCREEN
    // ==========================================

    // Fullscreen Toggle
    if (fullscreenBtn) {
        fullscreenBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            if (!document.fullscreenElement) {
                document.documentElement.requestFullscreen().catch(() => {});
                fullscreenBtn.textContent = '❌ Exit Fullscreen';
            } else {
                document.exitFullscreen().catch(() => {});
                fullscreenBtn.textContent = '⛶ Fullscreen';
            }
        });
    }

    // Quick Mute Toggle
    if (audioToggleBtn) {
        audioToggleBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            window.toddlerAudio.muted = !window.toddlerAudio.muted;
            audioToggleBtn.textContent = window.toddlerAudio.muted ? '🔇 Muted' : '🔊 Sound ON';
            audioToggleBtn.classList.toggle('muted-btn', window.toddlerAudio.muted);
        });
    }

    // Voice / Human Speech Toggle (OFF by default for authentic pure animal sounds)
    if (voiceToggleBtn) {
        voiceToggleBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            window.toddlerAudio.voiceEnabled = !window.toddlerAudio.voiceEnabled;
            voiceToggleBtn.textContent = window.toddlerAudio.voiceEnabled ? '🗣️ Voice: ON' : '🗣️ Voice: OFF';
            voiceToggleBtn.classList.toggle('active-pill', window.toddlerAudio.voiceEnabled);
            if (voiceToggleInput) voiceToggleInput.checked = window.toddlerAudio.voiceEnabled;
            triggerHaptic(30);
            window.toddlerAudio.playPop();
        });
    }

    // Parent Settings Modal (with 3-Tap Child Lock protection)
    let parentTapCount = 0;
    let parentTapResetTimeout = null;

    if (parentLockBtn) {
        parentLockBtn.addEventListener('pointerdown', (e) => {
            e.preventDefault();
            parentTapCount++;
            triggerHaptic(30);

            if (parentTapCount === 1) {
                parentLockBtn.textContent = '🔒 Tap 2 more times';
            } else if (parentTapCount === 2) {
                parentLockBtn.textContent = '🔒 Tap 1 more time';
            } else if (parentTapCount >= 3) {
                parentLockBtn.textContent = '⚙️ Grown-Ups';
                parentTapCount = 0;
                parentModal.classList.add('visible');
                return;
            }

            clearTimeout(parentTapResetTimeout);
            parentTapResetTimeout = setTimeout(() => {
                parentTapCount = 0;
                parentLockBtn.textContent = '⚙️ Grown-Ups';
            }, 2500);
        });
    }

    if (closeParentModalBtn) {
        closeParentModalBtn.addEventListener('pointerdown', () => {
            parentModal.classList.remove('visible');
        });
    }

    if (voiceToggleInput) {
        voiceToggleInput.addEventListener('change', (e) => {
            window.toddlerAudio.voiceEnabled = e.target.checked;
        });
    }

    if (sfxToggleInput) {
        sfxToggleInput.addEventListener('change', (e) => {
            window.toddlerAudio.muted = !e.target.checked;
        });
    }

    // Prevent accidental context menu or pull-to-refresh
    document.addEventListener('contextmenu', (e) => e.preventDefault());
});
