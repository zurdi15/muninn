import { CalendarDays } from 'lucide-vue-next'
import { mount } from '@vue/test-utils'
import { h } from 'vue'
import { describe, expect, it } from 'vitest'
import SectionCard from './SectionCard.vue'

describe('SectionCard', () => {
  it('provides a reusable, overflow-safe section boundary', () => {
    const wrapper = mount(SectionCard, {
      props: { icon: CalendarDays, title: 'Memoria', count: 3 },
      slots: { default: () => h('p', 'Contenido') },
    })

    expect(wrapper.get('section').classes()).toContain('min-w-0')
    expect(wrapper.get('h2').text()).toBe('Memoria')
    expect(wrapper.get('span').text()).toBe('3')
    expect(wrapper.text()).toContain('Contenido')
  })
})
