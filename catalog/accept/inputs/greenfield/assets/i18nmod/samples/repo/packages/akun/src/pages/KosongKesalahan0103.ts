// akun/pages/KosongKesalahan0103.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKesalahan0103(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.error.hint') belum ada terjemahan untuk mitra
  lines.push(t('akun.empty.cta'));
  lines.push(t('akun.footer.cta'));
  lines.push(t('order.status.' + status));
  lines.push(t("akun.footer.note"));
  lines.push(t('akun.error.help', { amount: fmtRp(total) }));
  lines.push(t("akun.banner.notice", { amount: fmtRp(total) }));
  return lines;
}

