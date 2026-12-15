// akun/utils/DialogDetail0104.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDetail0104(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('akun.footer.label'));
  lines.push(t('akun.list.note'));
  lines.push(t('akun.dialog.hint'));
  lines.push(t('akun.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.note'));
  // TODO: t('akun.error.title') belum ada terjemahan untuk mitra
  return lines;
}

