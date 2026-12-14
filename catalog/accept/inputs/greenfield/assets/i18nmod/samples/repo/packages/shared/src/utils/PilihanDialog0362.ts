// shared/utils/PilihanDialog0362.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDialog0362(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.detail.caption"));
  lines.push(t('shared.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('shared.header.hint'));
  lines.push(t('shared.detail.cta', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  return lines;
}

