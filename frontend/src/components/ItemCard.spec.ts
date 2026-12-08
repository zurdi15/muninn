import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import ItemCard from './ItemCard.vue'

describe('ItemCard', () => {
  it('allows long content to wrap and keeps actions touch-friendly', () => {
    const wrapper = mount(ItemCard, {
      props: {
        item: {
          id: 1,
          title: 'Un título especialmente largo que debe poder ocupar varias líneas en una pantalla pequeña',
          kind: 'pending',
          description: 'Una descripción larga tampoco debe forzar el ancho de la tarjeta ni provocar scroll horizontal.',
          expiration_date: null,
          created_at: '2025-01-01T00:00:00',
        },
      },
    })

    expect(wrapper.get('p').classes()).toContain('break-words')
    expect(wrapper.get('p + p').classes()).toContain('break-words')
    expect(wrapper.findAll('button').every((button) => button.classes().includes('touch-target'))).toBe(true)
  })
})
