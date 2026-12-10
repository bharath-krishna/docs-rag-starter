import {Redirect} from '@docusaurus/router';
import useBaseUrl from '@docusaurus/useBaseUrl';

// The site is docs-only, so the home page goes straight to the docs.
export default function Home() {
  return <Redirect to={useBaseUrl('/docs/')} />;
}
