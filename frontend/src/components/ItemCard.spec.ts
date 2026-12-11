import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import ItemCard from './ItemCard.vue'

const item = { id: 1, title: 'Renovar el bono', kind: 'pending' as const, expiration_date: null, created_at: '2025-01-01T00:00:00' }

describe('ItemCard', () => {
  it('emits assign and delete from its actions', async () => {
    const wrapper = mount(ItemCard, { props: { item } })

    await wrapper.get('button[aria-label="Asignar a fecha"]').trigger('click')
    await wrapper.get('button[aria-label="Eliminar"]').trigger('click')

    expect(wrapper.emitted('assign')).toEqual([[item]])
    expect(wrapper.emitted('delete')).toEqual([[1]])
  })

  it('does not offer a date for ideas', () => {
    const wrapper = mount(ItemCard, { props: { item: { ...item, kind: 'idea' as const } } })

    expect(wrapper.find('button[aria-label="Asignar a fecha"]').exists()).toBe(false)
  })
})
