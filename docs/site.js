const stage = document.querySelector('.stage')
if (stage) {
  const designs = [
    ['Spacecraft', 'White spacecraft with red wing tips', 0, 0],
    ['Heavy rover', 'Eight-wheel black rover with red trim', 0, 2],
    ['Twin pods', 'White spacecraft with twin red and white pods', 0, 1],
    ['Utility vehicle', 'Yellow utility vehicle with large tires', 1, 3]
  ]
  let current = 0
  document.querySelectorAll('figcaption button').forEach((button, index) => {
    button.hidden = false
    button.onclick = () => {
      current = (current + (index ? 1 : -1) + designs.length) % designs.length
      const [name, alt, col, row] = designs[current]
      const img = stage.querySelector('img')
      img.alt = alt
      img.style.transform = `translate(${-50 * col}%, ${-25 * row}%)`
      document.querySelector('figcaption span').textContent = `0${current + 1} / 04　 ${name}`
    }
  })
}
if (navigator.clipboard) {
  document.querySelectorAll('blockquote').forEach(box => {
    const button = document.createElement('button')
    button.textContent = 'Copy prompt'
    button.onclick = async () => {
      try {
        await navigator.clipboard.writeText(box.querySelector('p').textContent)
        button.textContent = 'Copied ✓'
      } catch {
        button.textContent = 'Select text to copy'
      }
    }
    box.append(button)
  })
}
