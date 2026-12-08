import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import AppHeader from './AppHeader.vue'

describe('AppHeader', () => {
  it('keeps both primary actions available at mobile widths', async () => {
    const wrapper = mount(AppHeader)

    expect(wrapper.get('button[aria-label="Probar Telegram"]').classes()).toContain('touch-target')
    expect(wrapper.get('button[aria-label="Probar Telegram"] span').classes()).toContain('hidden')
    expect(wrapper.get('button.btn-primary').classes()).toContain('touch-target')

    await wrapper.get('button[aria-label="Probar Telegram"]').trigger('click')
    await wrapper.get('button.btn-primary').trigger('click')

    expect(wrapper.emitted('testTelegram')).toHaveLength(1)
    expect(wrapper.emitted('newItem')).toHaveLength(1)
  })
})
