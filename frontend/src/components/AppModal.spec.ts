import { mount } from '@vue/test-utils'
import { h, nextTick } from 'vue'
import { describe, expect, it } from 'vitest'
import AppModal from './AppModal.vue'

describe('AppModal', () => {
  it('renders an accessible, viewport-safe dialog and closes from mobile-safe controls', async () => {
    const wrapper = mount(AppModal, {
      props: { open: true, title: 'Añadir a memoria' },
      slots: { default: () => h('p', 'Contenido') },
      attachTo: document.body,
    })

    const dialog = document.body.querySelector<HTMLElement>('[role="dialog"]')
    expect(dialog).not.toBeNull()
    expect(dialog?.getAttribute('aria-modal')).toBe('true')
    expect(dialog?.classList.contains('max-h-[calc(100dvh-1rem)]')).toBe(true)
    expect(dialog?.classList.contains('rounded-b-none')).toBe(true)

    const closeButton = document.body.querySelector<HTMLButtonElement>('button[aria-label="Cerrar"]')
    expect(closeButton).not.toBeNull()
    closeButton?.click()
    await nextTick()
    expect(wrapper.emitted('close')).toHaveLength(1)

    wrapper.unmount()
  })
})
