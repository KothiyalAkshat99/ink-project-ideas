// pengiriman/pages/DialogTabel0316.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTabel0316(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.subtitle'));
  lines.push(t('pengiriman.dialog.caption'));
  lines.push(t('pengiriman.banner.title', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.subtitle'));
  // TODO: t('pengiriman.detail.cta') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.header.label"));
  lines.push(t('pengiriman.dialog.note'));
  return lines;
}

