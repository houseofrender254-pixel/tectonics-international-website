const destinations = {'#v16-executive-name':'founder', '#professional-registration':'registration'};
function checkProfileLink() {
  if(Object.hasOwn(destinations,location.hash)) location.replace('../management-structure/index.html#'+destinations[location.hash]);
}
checkProfileLink();
addEventListener('hashchange',checkProfileLink);
