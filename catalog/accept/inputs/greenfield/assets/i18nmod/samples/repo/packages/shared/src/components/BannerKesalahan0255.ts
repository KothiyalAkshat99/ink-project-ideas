// shared/components/BannerKesalahan0255.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKesalahan0255(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.note'));
  lines.push(t('shared.header.caption'));
  lines.push(
    tp(
      'shared.count.orders',
      items.length,
    ),
  );
  lines.push(t("shared.list.caption", { amount: fmtRp(total) }));
  lines.push(t('shared.detail.cta'));
  lines.push(t('shared.summary.note'));
  return lines;
}

