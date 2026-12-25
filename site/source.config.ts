import { defineConfig } from 'fumadocs-mdx/config';

export default defineConfig({
  mdxOptions: {
    rehypeCodeOptions: {
      themes: { light: 'github-light', dark: 'github-dark' },
      // Shiki does not know Blood, and Rust is the closest that it does.
      langAlias: { blood: 'rust' },
    },
  },
});
