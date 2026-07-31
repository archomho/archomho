(() => {
  const canvas = document.getElementById("board");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const highScoreEl = document.getElementById("highScore");
  const overlay = document.getElementById("overlay");
  const overlayTitle = document.getElementById("overlayTitle");
  const overlayText = document.getElementById("overlayText");
  const startBtn = document.getElementById("startBtn");
  const touchControls = document.getElementById("touchControls");

  const GRID_SIZE = 20;
  const CELL = canvas.width / GRID_SIZE;
  const START_SPEED_MS = 130;
  const MIN_SPEED_MS = 60;
  const HIGH_SCORE_KEY = "snake_high_score";

  let snake, direction, nextDirection, food, score, speed, loopId, running, paused;

  function randomCell() {
    return {
      x: Math.floor(Math.random() * GRID_SIZE),
      y: Math.floor(Math.random() * GRID_SIZE),
    };
  }

  function placeFood() {
    let cell;
    do {
      cell = randomCell();
    } while (snake.some((s) => s.x === cell.x && s.y === cell.y));
    return cell;
  }

  function resetState() {
    const mid = Math.floor(GRID_SIZE / 2);
    snake = [
      { x: mid - 1, y: mid },
      { x: mid - 2, y: mid },
      { x: mid - 3, y: mid },
    ];
    direction = { x: 1, y: 0 };
    nextDirection = { x: 1, y: 0 };
    food = placeFood();
    score = 0;
    speed = START_SPEED_MS;
    paused = false;
    updateScore();
  }

  function updateScore() {
    scoreEl.textContent = score;
    highScoreEl.textContent = getHighScore();
  }

  function getHighScore() {
    return Number(localStorage.getItem(HIGH_SCORE_KEY) || 0);
  }

  function saveHighScoreIfNeeded() {
    if (score > getHighScore()) {
      localStorage.setItem(HIGH_SCORE_KEY, String(score));
    }
  }

  function showOverlay(title, text, buttonLabel) {
    overlayTitle.textContent = title;
    overlayText.textContent = text;
    startBtn.textContent = buttonLabel;
    overlay.classList.remove("hidden");
  }

  function hideOverlay() {
    overlay.classList.add("hidden");
  }

  function draw() {
    ctx.fillStyle = "#101a10";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // subtle grid
    ctx.strokeStyle = "#ffffff08";
    for (let i = 1; i < GRID_SIZE; i++) {
      ctx.beginPath();
      ctx.moveTo(i * CELL, 0);
      ctx.lineTo(i * CELL, canvas.height);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i * CELL);
      ctx.lineTo(canvas.width, i * CELL);
      ctx.stroke();
    }

    // food
    ctx.fillStyle = "#f87171";
    const fx = food.x * CELL + CELL / 2;
    const fy = food.y * CELL + CELL / 2;
    ctx.beginPath();
    ctx.arc(fx, fy, CELL / 2.4, 0, Math.PI * 2);
    ctx.fill();

    // snake
    snake.forEach((segment, i) => {
      ctx.fillStyle = i === 0 ? "#4ade80" : "#22c55e";
      const pad = 1.5;
      ctx.fillRect(
        segment.x * CELL + pad,
        segment.y * CELL + pad,
        CELL - pad * 2,
        CELL - pad * 2
      );
    });
  }

  function tick() {
    if (paused) return;

    direction = nextDirection;
    const head = {
      x: snake[0].x + direction.x,
      y: snake[0].y + direction.y,
    };

    const hitsWall =
      head.x < 0 || head.x >= GRID_SIZE || head.y < 0 || head.y >= GRID_SIZE;
    const hitsSelf = snake.some((s) => s.x === head.x && s.y === head.y);

    if (hitsWall || hitsSelf) {
      gameOver();
      return;
    }

    snake.unshift(head);

    if (head.x === food.x && head.y === food.y) {
      score += 10;
      updateScore();
      food = placeFood();
      speed = Math.max(MIN_SPEED_MS, speed - 3);
      restartLoop();
    } else {
      snake.pop();
    }

    draw();
  }

  function restartLoop() {
    clearInterval(loopId);
    loopId = setInterval(tick, speed);
  }

  function startGame() {
    resetState();
    hideOverlay();
    running = true;
    draw();
    restartLoop();
  }

  function gameOver() {
    running = false;
    clearInterval(loopId);
    saveHighScoreIfNeeded();
    updateScore();
    showOverlay("המשחק נגמר!", `הניקוד שלך: ${score}`, "שחק שוב");
  }

  function togglePause() {
    if (!running) return;
    paused = !paused;
    if (paused) {
      showOverlay("מושהה", "לחצו רווח כדי להמשיך", "המשך");
    } else {
      hideOverlay();
    }
  }

  function setDirection(dx, dy) {
    // prevent reversing directly into the snake
    if (direction.x === -dx && direction.y === -dy) return;
    nextDirection = { x: dx, y: dy };
  }

  const KEY_MAP = {
    ArrowUp: [0, -1],
    ArrowDown: [0, 1],
    ArrowLeft: [-1, 0],
    ArrowRight: [1, 0],
    w: [0, -1],
    s: [0, 1],
    a: [-1, 0],
    d: [1, 0],
  };

  window.addEventListener("keydown", (e) => {
    if (e.code === "Space") {
      e.preventDefault();
      if (!running) {
        startGame();
      } else {
        togglePause();
      }
      return;
    }

    const mapped = KEY_MAP[e.key];
    if (!mapped) return;
    e.preventDefault();

    if (!running) {
      startGame();
    }
    if (paused) return;
    setDirection(mapped[0], mapped[1]);
  });

  touchControls.addEventListener("click", (e) => {
    const btn = e.target.closest(".tc-btn");
    if (!btn) return;
    if (!running) {
      startGame();
      return;
    }
    if (paused) return;
    const dir = btn.dataset.dir;
    const map = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
    const [dx, dy] = map[dir];
    setDirection(dx, dy);
  });

  startBtn.addEventListener("click", () => {
    if (paused) {
      togglePause();
    } else {
      startGame();
    }
  });

  // swipe support
  let touchStart = null;
  canvas.addEventListener("touchstart", (e) => {
    const t = e.touches[0];
    touchStart = { x: t.clientX, y: t.clientY };
  });
  canvas.addEventListener("touchend", (e) => {
    if (!touchStart) return;
    const t = e.changedTouches[0];
    const dx = t.clientX - touchStart.x;
    const dy = t.clientY - touchStart.y;
    if (Math.abs(dx) > Math.abs(dy)) {
      if (Math.abs(dx) > 20) setDirection(dx > 0 ? 1 : -1, 0);
    } else {
      if (Math.abs(dy) > 20) setDirection(0, dy > 0 ? 1 : -1);
    }
    touchStart = null;
  });

  // initial state
  resetState();
  draw();
  showOverlay("סנייק", "לחצו על מקש חץ כדי להתחיל", "התחל משחק");
})();
