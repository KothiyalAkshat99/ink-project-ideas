// promo/components/DialogDetail0375.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDetail0375(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.note'));
  lines.push(t('promo.list.note', { amount: fmtRp(total) }));
  lines.push(t("promo.footer.notice"));
  lines.push("pakai t('promo.summary.note') untuk teks");
  lines.push(t('promo.error.action', { amount: fmtRp(total) }));
  // TODO: t('promo.footer.help') belum ada terjemahan untuk mitra
  lines.push(t("promo.error.title"));
  return lines;
}

