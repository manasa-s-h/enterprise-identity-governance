
import Keycloak from 'keycloak-js'

const keycloak = new Keycloak({
  url: 'http://localhost:8080',
  realm: 'identityguard',
  clientId: 'identityguard-api',
})

export default keycloak
