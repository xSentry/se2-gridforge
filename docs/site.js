const picker = document.querySelector('.picker')
if (picker) {
  const image = document.querySelector('.model img')
  const caption = document.querySelector('figcaption span')
  picker.hidden = false
  picker.querySelectorAll('button').forEach(button => {
    button.addEventListener('click', () => {
      picker.querySelector('[aria-pressed="true"]').setAttribute('aria-pressed', 'false')
      button.setAttribute('aria-pressed', 'true')
      const cell = Number(button.dataset.select)
      image.style.transform = `translate(${-50 * (cell % 2)}%, ${-25 * Math.floor(cell / 2)}%)`
      image.alt = caption.textContent = button.getAttribute('aria-label')
    })
  })
}

const viewer = document.querySelector('dialog')
if (viewer?.showModal) {
  const links = Array.from(document.querySelectorAll('.models a'))
  let current = 0
  function select(index) {
    current = (index + links.length) % links.length
    const link = links[current]
    viewer.querySelector('.preview').replaceChildren(link.querySelector('.tile').cloneNode())
    viewer.querySelector('h2').textContent = link.textContent.trim()
  }
  links.forEach((link, index) => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      select(index)
      viewer.showModal()
    })
  })
  viewer.querySelector('#prev').onclick = () => select(current - 1)
  viewer.querySelector('#next').onclick = () => select(current + 1)
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') select(current - 1)
    if (event.key === 'ArrowRight') select(current + 1)
  })
  viewer.querySelector('h2').setAttribute('aria-live', 'polite')
}

if (navigator.clipboard) {
  document.querySelectorAll('blockquote').forEach(box => {
    const button = document.createElement('button')
    button.textContent = 'Copy prompt'
    const status = document.createElement('span')
    status.setAttribute('role', 'status')
    let timer
    button.onclick = async () => {
      clearTimeout(timer)
      try {
        await navigator.clipboard.writeText(box.querySelector('p').textContent)
        status.textContent = 'Copied'
      } catch {
        status.textContent = 'Select the prompt and copy it manually.'
      }
      timer = setTimeout(() => { status.textContent = '' }, 3500)
    }
    box.append(button, status)
  })
}
