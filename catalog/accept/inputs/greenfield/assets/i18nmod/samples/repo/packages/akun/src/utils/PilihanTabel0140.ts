// akun/utils/PilihanTabel0140.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTabel0140(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.detail.help') untuk teks");
  lines.push(t("akun.list.action"));
  lines.push(t("akun.footer.notice"));
  lines.push(t('akun.list.label', { amount: fmtRp(total) }));
  lines.push(t('akun.banner.action', { amount: fmtRp(total) }));
  return lines;
}

