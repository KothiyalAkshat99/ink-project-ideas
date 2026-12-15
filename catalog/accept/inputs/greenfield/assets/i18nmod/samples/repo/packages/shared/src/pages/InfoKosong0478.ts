// shared/pages/InfoKosong0478.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKosong0478(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.detail.note'));
  lines.push(
    tp(
      "shared.count.photos",
      items.length,
    ),
  );
  lines.push(t('shared.footer.note', { amount: fmtRp(total) }));
  lines.push(t('shared.form.cta'));
  lines.push(t('shared.header.subtitle'));
  lines.push(t('shared.detail.note', { amount: fmtRp(total) }));
  lines.push(t('shared.detail.cta', { amount: fmtRp(total) }));
  return lines;
}

