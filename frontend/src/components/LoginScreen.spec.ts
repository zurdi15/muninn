import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import LoginScreen from './LoginScreen.vue'

describe('LoginScreen', () => {
  it('sends the SSO button to the backend login route', () => {
    const link = mount(LoginScreen).get('a')

    expect(link.attributes('href')).toBe('/api/auth/login')
    expect(link.text()).toBe('SSO')
  })
})
