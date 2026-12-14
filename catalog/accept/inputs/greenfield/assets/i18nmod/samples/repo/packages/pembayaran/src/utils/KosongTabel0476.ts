// pembayaran/utils/KosongTabel0476.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTabel0476(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.empty.cta"));
  lines.push(t('pembayaran.footer.title', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.footer.label"));
  lines.push(t('pembayaran.dialog.subtitle'));
  lines.push(t('pembayaran.summary.label', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.action'));
  // TODO: t('pembayaran.summary.help') belum ada terjemahan untuk mitra
  return lines;
}

