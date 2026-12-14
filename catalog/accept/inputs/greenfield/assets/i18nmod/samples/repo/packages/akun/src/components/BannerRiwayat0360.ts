// akun/components/BannerRiwayat0360.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0360(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.label'));
  lines.push(t('akun.summary.title'));
  lines.push(t('akun.header.caption'));
  lines.push(t("akun.footer.hint"));
  lines.push(t('akun.empty.title', { amount: fmtRp(total) }));
  return lines;
}

