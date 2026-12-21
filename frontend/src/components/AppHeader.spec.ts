import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeAll, describe, expect, it } from 'vitest'
import AppHeader from './AppHeader.vue'

// the menu is rendered outside the header
async function openMenu(user?: string) {
  const wrapper = mount(AppHeader, { props: { user }, attachTo: document.body })
  await wrapper.get('button[aria-label="Menú de usuario"]').trigger('click')
  await flushPromises()
  const entry = (label: string) =>
    [...document.body.querySelectorAll('button')].find((button) => button.textContent?.trim() === label)
  return { wrapper, entry }
}

describe('AppHeader', () => {
  // jsdom has no modal dialogs, which is how the menu opens on a narrow screen
  beforeAll(() => {
    HTMLDialogElement.prototype.showModal = function () { this.open = true }
    HTMLDialogElement.prototype.close = function () { this.open = false }
  })
  afterEach(() => {
    document.body.innerHTML = ''
  })

  it('emits the new item action', async () => {
    const wrapper = mount(AppHeader)
    await wrapper.findAll('button').find((button) => button.text() === 'Nuevo')!.trigger('click')

    expect(wrapper.emitted('newItem')).toHaveLength(1)
  })

  it('offers the notification test in the user menu', async () => {
    const { wrapper, entry } = await openMenu('ana')
    entry('Probar aviso')!.click()

    expect(wrapper.emitted('testNotification')).toHaveLength(1)
    wrapper.unmount()
  })

  it('offers logout only when there is a session', async () => {
    const anonymous = await openMenu()
    expect(anonymous.entry('Cerrar sesión')).toBeUndefined()
    anonymous.wrapper.unmount()
    document.body.innerHTML = ''

    const { wrapper, entry } = await openMenu('ana')
    entry('Cerrar sesión')!.click()

    expect(wrapper.emitted('logout')).toHaveLength(1)
    wrapper.unmount()
  })
})
