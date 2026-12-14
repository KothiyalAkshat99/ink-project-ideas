// akun/pages/InfoMenu0172.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0172(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.action'));
  // TODO: t('akun.footer.hint') belum ada terjemahan untuk mitra
  lines.push(t('akun.banner.note'));
  // TODO: t('akun.form.caption') belum ada terjemahan untuk mitra
  lines.push(t('akun.form.hint', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.help'));
  return lines;
}

