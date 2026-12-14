// akun/utils/CatatanCatatan0473.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanCatatan0473(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.detail.help') belum ada terjemahan untuk mitra
  lines.push(t('akun.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t('akun.empty.note', { amount: fmtRp(total) }));
  // TODO: t('akun.dialog.note') belum ada terjemahan untuk mitra
  lines.push(t("akun.footer.hint", { amount: fmtRp(total) }));
  return lines;
}

