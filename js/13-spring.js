function springMotionEnabled() {
  return (
    document.documentElement.dataset.reduceMotion !== "true" &&
    !window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

let activeSpringButton = null;
let activeSpringPointer = null;

document.addEventListener("pointerdown", (event) => {
  if (event.button !== 0 || !springMotionEnabled()) {
    return;
  }

  const button = event.target.closest("button");

  if (
    !button ||
    button.disabled ||
    button.matches(
      ".play-button, .launch-ring-button, .corner-tile, .settings-swatch"
    )
  ) {
    return;
  }

  if (button._springReleaseTimer) {
    clearTimeout(button._springReleaseTimer);
    button._springReleaseTimer = null;
  }

  button.classList.remove("spring-release");
  button.style.removeProperty("--spring-release-duration");
  activeSpringButton = button;
  activeSpringPointer = {
    id: event.pointerId,
    lastY: event.clientY,
    lastTime: performance.now(),
    velocityY: 0,
  };
  button.classList.add("spring-active");
  button.style.setProperty("--spring-scale", "0.96");

  try {
    button.setPointerCapture(event.pointerId);
  } catch {
    // Pointer capture is best-effort.
  }
});

document.addEventListener(
  "pointermove",
  (event) => {
    if (
      !activeSpringButton ||
      !activeSpringPointer ||
      event.pointerId !== activeSpringPointer.id
    ) {
      return;
    }

    const now = performance.now();
    const elapsed = Math.max(
      (now - activeSpringPointer.lastTime) / 1000,
      0.001
    );
    const deltaY = event.clientY - activeSpringPointer.lastY;
    activeSpringPointer.velocityY =
      0.65 * (deltaY / elapsed) +
      0.35 * activeSpringPointer.velocityY;
    activeSpringPointer.lastY = event.clientY;
    activeSpringPointer.lastTime = now;
  },
  { passive: true }
);

function releaseSpringButton(event) {
  if (
    !activeSpringButton ||
    !activeSpringPointer ||
    (event.pointerId !== undefined &&
      event.pointerId !== activeSpringPointer.id)
  ) {
    return;
  }

  const button = activeSpringButton;
  const releaseVelocity = Math.max(
    -2.2,
    Math.min(2.2, -activeSpringPointer.velocityY * 0.001)
  );
  const pointerId = activeSpringPointer.id;
  activeSpringButton = null;
  activeSpringPointer = null;

  try {
    button.releasePointerCapture(pointerId);
  } catch {
    // Pointer capture is best-effort.
  }

  if (!springMotionEnabled()) {
    button.classList.remove("spring-active", "spring-release");
    button.style.removeProperty("--spring-scale");
    button.style.removeProperty("--spring-release-duration");
    return;
  }

  const duration = Math.round(
    Math.max(180, Math.min(380, 260 - releaseVelocity * 35))
  );
  button.style.setProperty(
    "--spring-release-duration",
    `${duration}ms`
  );
  button.classList.add("spring-release");
  if (button._springReleaseTimer) {
    clearTimeout(button._springReleaseTimer);
  }
  button._springReleaseTimer = setTimeout(() => {
    button.classList.remove("spring-active", "spring-release");
    button.style.removeProperty("--spring-scale");
    button.style.removeProperty("--spring-release-duration");
    button._springReleaseTimer = null;
  }, duration + 80);
}

document.addEventListener("pointerup", releaseSpringButton);
document.addEventListener("pointercancel", releaseSpringButton);

function attachBoundaryBounce(element) {
  if (element._springBound) {
    return;
  }

  element._springBound = true;
  let offset = 0;
  let velocity = 0;
  let frameId = null;
  let previous = performance.now();

  const setOffset = () => {
    element.style.transform = `translate3d(0, ${offset.toFixed(2)}px, 0)`;
  };

  const settle = () => {
    offset = 0;
    velocity = 0;
    if (frameId) {
      cancelAnimationFrame(frameId);
      frameId = null;
    }
    element.style.removeProperty("transform");
    element.classList.remove("spring-bouncing");
  };

  const frame = (now) => {
    const delta = Math.min((now - previous) / 1000, 1 / 30);
    previous = now;
    const stiffness = 180;
    const damping = 2 * Math.sqrt(stiffness);
    velocity += (-stiffness * offset - damping * velocity) * delta;
    offset += velocity * delta;

    if (Math.abs(offset) < 0.08 && Math.abs(velocity) < 0.08) {
      settle();
      return;
    }

    setOffset();
    frameId = requestAnimationFrame(frame);
  };

  element.addEventListener(
    "wheel",
    (event) => {
      if (
        !springMotionEnabled() ||
        element.scrollHeight <= element.clientHeight + 1
      ) {
        return;
      }

      const atTop = element.scrollTop <= 0;
      const atBottom =
        element.scrollTop + element.clientHeight >=
        element.scrollHeight - 1;
      const pullingUp = atTop && event.deltaY < 0;
      const pullingDown = atBottom && event.deltaY > 0;

      if (!pullingUp && !pullingDown) {
        return;
      }

      event.preventDefault();
      offset = Math.max(
        -28,
        Math.min(28, offset + event.deltaY * 0.16)
      );
      velocity = Math.max(
        -600,
        Math.min(
          600,
          velocity + event.deltaY * 2.4
        )
      );
      previous = performance.now();
      element.classList.add("spring-bouncing");
      setOffset();

      if (!frameId) {
        frameId = requestAnimationFrame(frame);
      }
    },
    { passive: false }
  );
}

document
  .querySelectorAll(
    ".crash-column, .settings-panel, .download-panel-stack, " +
      ".manage-content, .folder-sidebar, .version-sidebar, " +
      ".crash-log-content, .crash-advice"
  )
  .forEach(attachBoundaryBounce);
