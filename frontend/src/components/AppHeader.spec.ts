import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import AppHeader from './AppHeader.vue'

describe('AppHeader', () => {
  it('emits both primary actions', async () => {
    const wrapper = mount(AppHeader)

    await wrapper.get('button[aria-label="Probar Telegram"]').trigger('click')
    await wrapper.findAll('button').find((button) => button.text() === 'Nuevo')!.trigger('click')

    expect(wrapper.emitted('testTelegram')).toHaveLength(1)
    expect(wrapper.emitted('newItem')).toHaveLength(1)
  })

  it('offers logout only when there is a session', async () => {
    expect(mount(AppHeader).find('button[aria-label="Cerrar sesión"]').exists()).toBe(false)

    const wrapper = mount(AppHeader, { props: { canLogout: true } })
    await wrapper.get('button[aria-label="Cerrar sesión"]').trigger('click')

    expect(wrapper.emitted('logout')).toHaveLength(1)
  })
})
