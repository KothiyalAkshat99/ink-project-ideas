// pengiriman/pages/MenuRingkasan0133.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRingkasan0133(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.list.cta'));
  lines.push(t("pengiriman.list.note", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.list.action'));
  lines.push(t("pengiriman.form.subtitle"));
  return lines;
}

