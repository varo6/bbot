import type { BaseLayoutProps } from 'fumadocs-ui/layouts/shared';
import { appName, repoUrl } from './shared';

export function baseOptions(): BaseLayoutProps {
  return {
    nav: {
      title: (
        <>
          <img src="/icon.svg" alt="" width={26} height={26} />
          <span className="text-lg font-bold">{appName}</span>
        </>
      ),
    },
    githubUrl: repoUrl,
  };
}
