import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App.vue'
import AppHeader from './components/AppHeader.vue'
import LoginScreen from './components/LoginScreen.vue'
import { api } from './lib/api'

describe('App', () => {
  afterEach(() => vi.restoreAllMocks())

  it('shows neither the app nor the login until the session is known', async () => {
    let answer!: (session: { enabled: boolean; user: string | null }) => void
    vi.spyOn(api, 'session').mockReturnValue(new Promise((resolve) => { answer = resolve }))
    const dashboard = vi.spyOn(api, 'dashboard')

    const wrapper = mount(App)
    await flushPromises()

    expect(wrapper.findComponent(AppHeader).exists()).toBe(false)
    expect(wrapper.findComponent(LoginScreen).exists()).toBe(false)

    answer({ enabled: true, user: null })
    await flushPromises()

    expect(wrapper.findComponent(LoginScreen).exists()).toBe(true)
    expect(wrapper.findComponent(AppHeader).exists()).toBe(false)
    expect(dashboard).not.toHaveBeenCalled()
  })
})
