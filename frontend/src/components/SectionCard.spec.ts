import { CalendarDays } from '@lucide/vue'
import { mount } from '@vue/test-utils'
import { h } from 'vue'
import { describe, expect, it } from 'vitest'
import SectionCard from './SectionCard.vue'

describe('SectionCard', () => {
  it('shows its title, count and content', () => {
    const wrapper = mount(SectionCard, {
      props: { icon: CalendarDays, title: 'Memoria', count: 3 },
      slots: { default: () => h('p', 'Contenido') },
    })

    expect(wrapper.get('h2').text()).toContain('Memoria')
    expect(wrapper.text()).toContain('3')
    expect(wrapper.text()).toContain('Contenido')
  })
})
