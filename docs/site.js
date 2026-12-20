const copy = document.querySelector('#copy')
const command = document.querySelector('#command')
const unix = document.querySelector('#unix')
const windows = document.querySelector('#windows')
const download = document.querySelector('#download')
const requirements = document.querySelector('#requirements')
const unixCommand = command.textContent
const unixRequirements = requirements.textContent
function selectPlatform(isWindows) {
  windows.setAttribute('aria-pressed', String(isWindows))
  unix.setAttribute('aria-pressed', String(!isWindows))
  command.textContent = isWindows ? 'irm https://yashkhandelwal.me/ttype/install.ps1 | iex' : unixCommand
  requirements.textContent = isWindows ? 'Install Python 3.12, then run this command in PowerShell.' : unixRequirements
  const extension = isWindows ? 'ps1' : 'sh'
  download.href = 'install.' + extension
  download.download = 'install-ttype.' + extension
  copy.textContent = 'Copy'
}
windows.onclick = () => selectPlatform(true)
unix.onclick = () => selectPlatform(false)
selectPlatform(/^Win/i.test(navigator.userAgentData?.platform || navigator.platform))
copy.onclick = async () => {
  try {
    await navigator.clipboard.writeText(command.textContent)
    copy.textContent = 'Copied'
  } catch {
    const range = document.createRange()
    range.selectNodeContents(command)
    const selection = getSelection()
    selection.removeAllRanges()
    selection.addRange(range)
    copy.textContent = 'Selected'
  }
  setTimeout(() => { copy.textContent = 'Copy' }, 2000)
}

// The interactive note is local to this browser. Never send text to a server.
const demo = document.querySelector('#demo')
const tasks = document.querySelector('#tasks')
const title = document.querySelector('#title')
const idea = document.querySelector('#idea')
const statusLabel = document.querySelector('#status')
const count = document.querySelector('#count')
const section = demo.querySelector('details')
const actions = document.querySelector('#actions')
const menu = document.querySelector('#menu')
const expand = document.querySelector('#expand')
const storeKey = 'ttype-demo-v1'
const initial = { title: title.value, idea: idea.value,
  tasks: Array.from(tasks.children, row => [row.lastElementChild.value, row.firstElementChild.checked]) }
let saveTimer, typingTimer

function task(text, done = false) {
  const row = document.createElement('div')
  const check = document.createElement('input')
  check.type = 'checkbox'
  check.checked = done
  const input = document.createElement('input')
  input.type = 'text'
  input.value = text
  input.placeholder = 'New task'
  input.autocomplete = 'off'
  input.maxLength = 100
  row.append(check, input)
  return row
}

function update() {
  let done = 0
  Array.from(tasks.children).forEach((row, i) => {
    const [check, input] = row.children
    if (check.checked) done++
    check.setAttribute('aria-label', input.value || 'Complete task ' + (i + 1))
    input.setAttribute('aria-label', 'Task ' + (i + 1))
  })
  count.textContent = done + '/' + tasks.children.length
  idea.style.setProperty('--length', Math.max(1, Array.from(idea.value).length) + 'ch')
}

function save() {
  update()
  clearTimeout(saveTimer)
  try {
    localStorage.setItem(storeKey, JSON.stringify({
      title: title.value, idea: idea.value,
      tasks: Array.from(tasks.children, row => [row.lastElementChild.value, row.firstElementChild.checked])
    }))
    statusLabel.textContent = 'Saving…'
    statusLabel.classList.add('saving')
    saveTimer = setTimeout(() => {
      statusLabel.classList.remove('saving')
      statusLabel.textContent = 'Saved'
    }, 450)
  } catch {
    statusLabel.classList.remove('saving')
    statusLabel.textContent = 'Preview'
  }
}

function render(note) {
  title.value = note.title
  idea.value = note.idea
  tasks.replaceChildren(...note.tasks.map(([text, done]) => task(text, done)))
  section.open = true
  update()
}

function stopTyping() {
  if (!typingTimer) return
  clearTimeout(typingTimer)
  typingTimer = null
  idea.value = initial.idea
  update()
}

let stored
try { stored = JSON.parse(localStorage.getItem(storeKey)) } catch {}
if (stored && typeof stored.title === 'string' && typeof stored.idea === 'string' &&
    Array.isArray(stored.tasks) && stored.tasks.every(row => Array.isArray(row) && typeof row[0] === 'string')) {
  render(stored)
} else {
  render(initial)
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    idea.value = ''
    update()
    function type() {
      idea.value += initial.idea[idea.value.length]
      update()
      typingTimer = idea.value === initial.idea ? null : setTimeout(type, 68)
    }
    typingTimer = setTimeout(type, 450)
  }
}
demo.addEventListener('pointerdown', stopTyping)
demo.addEventListener('focusin', stopTyping)
demo.addEventListener('input', save)

function addTask(after) {
  section.open = true
  const row = task('')
  if (after) after.after(row)
  else tasks.append(row)
  save()
  row.lastElementChild.focus()
}

tasks.addEventListener('keydown', event => {
  const input = event.target
  if (input.type !== 'text' || event.isComposing) return
  const row = input.parentElement
  if (event.key === 'Enter') {
    event.preventDefault()
    if (input.value.trim()) addTask(row)
    else {
      if (tasks.children.length > 1) row.remove()
      save()
      idea.focus()
    }
  } else if (event.key === 'Backspace' && !input.value && tasks.children.length > 1) {
    event.preventDefault()
    const target = row.previousElementSibling || row.nextElementSibling
    row.remove()
    save()
    target.lastElementChild.focus()
  }
})
document.querySelector('#try').onclick = () => {
  stopTyping()
  section.open = true
  const next = tasks.querySelector('input:not(:checked) + input') || title
  next.focus({preventScroll:true})
  next.select()
  demo.scrollIntoView({block:'center'})
}

function showMenu(open) {
  actions.setAttribute('aria-expanded', String(open))
  menu.hidden = !open
}
actions.onclick = () => showMenu(menu.hidden)
document.querySelector('#newTask').onclick = () => {
  showMenu(false)
  addTask()
}
document.querySelector('#reset').onclick = () => {
  showMenu(false)
  render(initial)
  save()
  actions.focus()
}
document.addEventListener('click', event => {
  if (event.target !== actions && !menu.contains(event.target)) showMenu(false)
})

function zoom(open) {
  if (open) demo.parentElement.style.minHeight = demo.parentElement.offsetHeight + 'px'
  else demo.parentElement.style.minHeight = ''
  demo.classList.toggle('expanded', open)
  expand.setAttribute('aria-pressed', String(open))
  expand.setAttribute('aria-label', open ? 'Close expanded demo' : 'Expand demo')
  for (const node of document.querySelectorAll('header, .pitch, .guide')) node.inert = open
  if (!open) expand.focus({ preventScroll:true })
}
expand.onclick = () => zoom(!demo.classList.contains('expanded'))
demo.onclick = event => {
  if (event.target === demo || event.target.closest('a')) zoom(false)
}
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return
  if (!menu.hidden) {
    showMenu(false)
    actions.focus()
  } else if (demo.classList.contains('expanded')) zoom(false)
})
