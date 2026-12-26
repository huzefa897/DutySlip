// Shows a Sketchfab model with the camera pulled back. The embed link has no
// zoom setting, so this needs Sketchfab's viewer script.
const VERSION = '1.12.1'
const SCRIPT = `https://static.sketchfab.com/api/sketchfab-viewer-${VERSION}.js`
// How much further than the model's own starting view; higher is smaller
const DISTANCE = 1

function withViewer(ready, failed) {
  if (window.Sketchfab) return ready()
  const script = document.createElement('script')
  script.src = SCRIPT
  script.onload = ready
  script.onerror = () => {
    script.remove()
    failed()
  }
  document.head.appendChild(script)
}

function pullBack(viewer) {
  viewer.getCameraLookAt((error, camera) => {
    if (error) return
    const { position, target } = camera
    const further = position.map((value, axis) => target[axis] + (value - target[axis]) * DISTANCE)
    viewer.setCameraLookAt(further, target, 0)
  })
}

export function showModel(frame, id, failed) {
  withViewer(() => {
    new window.Sketchfab(VERSION, frame).init(id, {
      autostart: 1,
      autospin: 0.2,
      success: viewer => {
        viewer.start()
        viewer.addEventListener('viewerready', () => pullBack(viewer))
      },
      error: failed,
    })
  }, failed)
}
