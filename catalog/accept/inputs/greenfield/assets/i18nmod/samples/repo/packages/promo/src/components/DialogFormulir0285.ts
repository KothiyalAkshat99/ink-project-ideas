// promo/components/DialogFormulir0285.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0285(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.footer.notice'));
  // TODO: t('promo.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.help', { amount: fmtRp(total) }));
  // TODO: t('promo.list.caption') belum ada terjemahan untuk mitra
  return lines;
}

