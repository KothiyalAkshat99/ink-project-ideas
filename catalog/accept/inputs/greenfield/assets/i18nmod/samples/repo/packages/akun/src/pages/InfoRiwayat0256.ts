// akun/pages/InfoRiwayat0256.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRiwayat0256(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.footer.caption"));
  lines.push(t('akun.summary.label'));
  lines.push(t("akun.empty.help"));
  return lines;
}

