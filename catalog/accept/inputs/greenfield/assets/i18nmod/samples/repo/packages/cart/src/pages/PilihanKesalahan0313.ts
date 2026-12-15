// cart/pages/PilihanKesalahan0313.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0313(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.hint', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.dialog.subtitle') untuk teks");
  lines.push(t('cart.banner.note'));
  lines.push(t('cart.footer.notice'));
  lines.push(t ('cart.empty.help'));
  // TODO: t('cart.summary.help') belum ada terjemahan untuk mitra
  lines.push(t('cart.list.cta'));
  return lines;
}

